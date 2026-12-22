/*
 * scsi_subr.c -- SPARC (provisional file name).
 *
 * plan 982 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b8f08, 0xf00b949c), its data
 * [0xf011f4e8, 0xf011f9c8) and its bss at 0xf0131808.  The structure,
 * field and static variable names are provisional (the original keeps no
 * local names); the size of the name buffer is not fixed by the bytes.
 */

typedef unsigned char	u_char;
typedef unsigned short	u_short;
typedef unsigned int	u_int;

#define SLEEP_FUNC	((int (*)())1)
#define NULL_FUNC	((int (*)())0)
#define B_READ		0x1

struct map;

struct sc_buf {				/* provisional, 68 bytes */
	int		b_flags;	/* +0 */
	int		b_4[4];		/* +4 */
	int		b_bcount;	/* +20 */
	int		b_24[2];	/* +24 */
	char		*b_addr;	/* +32 */
	int		b_36[8];	/* +36 */
};

struct sc_tran;

struct sc_addr {			/* provisional */
	struct sc_tran	*a_tran;	/* +0 */
	u_short		a_target;	/* +4 */
	u_char		a_lun;		/* +6 */
	u_char		a_7;		/* +7 */
};

struct sc_dev {				/* provisional */
	int		d_0;		/* +0 */
	struct sc_addr	d_addr;		/* +4 */
};

struct sc_cdb {				/* provisional */
	u_int		c_cmd:8;	/* +0 */
	u_int		c_lun:3;	/* +1 */
	u_int		c_b1:5;
	u_int		c_b2:8;		/* +2 */
	u_int		c_b3:8;		/* +3 */
	u_char		c_b4;		/* +4 */
	u_char		c_b5;
	u_char		c_b6;
	u_char		c_b7;
	u_char		c_b8;
	u_char		c_b9;
	u_char		c_b10;
	u_char		c_b11;
};

struct sc_pkt {				/* provisional */
	struct sc_pkt	*p_next;	/* +0 */
	struct sc_addr	p_addr;		/* +4 */
	int		p_12;		/* +12 */
	void		(*p_comp)();	/* +16 */
	int		p_pflags;	/* +20 */
	int		p_24;		/* +24 */
	u_char		*p_scbp;	/* +28 */
	struct sc_cdb	*p_cdbp;	/* +32 */
	int		p_36;		/* +36 */
	u_int		p_reason:8;	/* +40 */
	u_int		p_41:8;		/* +41 */
	u_int		p_42:16;	/* +42 */
};

extern struct map	*iopbmap;

extern int		pkt_transport(), us_spin(), blkclr(), rmalloc(), rmfree(), sprintf();
extern struct sc_pkt	*scsi_resalloc();
extern void		scsi_resfree();

void			scsi_pollintr();

static int	scsi_poll_busycnt = 60;

int
scsi_poll(pkt)
	register struct sc_pkt *pkt;
{
	register int busy, rval = -1, savef;
	register void (*savec)();

	savef = pkt->p_pflags;
	savec = pkt->p_comp;
	pkt->p_pflags |= 1;
	pkt->p_comp = scsi_pollintr;
	for (busy = 0; busy < scsi_poll_busycnt; busy++) {
		if (pkt_transport(pkt) != 1)
			break;
		if (pkt->p_reason == 1 && pkt->p_41 == 0)
			us_spin(10000);
		else if (pkt->p_reason != 0)
			break;
		else if ((*pkt->p_scbp & 0x3e) == 8)
			us_spin(1000000);
		else {
			rval = 0;
			break;
		}
	}
	pkt->p_pflags = savef;
	pkt->p_comp = savec;
	if (busy >= scsi_poll_busycnt && rval == 0)
		return (busy);
	return (rval);
}

void
scsi_pollintr()
{
}

void
makecom_g0(pkt, devp, flag, cmd, addr, cnt)
	struct sc_pkt *pkt;
	struct sc_dev *devp;
	int flag, cmd, addr, cnt;
{
	pkt->p_addr = devp->d_addr;
	pkt->p_pflags = flag;
	pkt->p_cdbp->c_cmd = cmd;
	pkt->p_cdbp->c_lun = pkt->p_addr.a_lun;
	pkt->p_cdbp->c_b1 = addr >> 16;
	pkt->p_cdbp->c_b2 = addr >> 8;
	pkt->p_cdbp->c_b3 = addr;
	pkt->p_cdbp->c_b4 = cnt;
}

void
makecom_g0_s(pkt, devp, flag, cmd, cnt, fixbit)
	struct sc_pkt *pkt;
	struct sc_dev *devp;
	int flag, cmd, cnt, fixbit;
{
	pkt->p_addr = devp->d_addr;
	pkt->p_pflags = flag;
	pkt->p_cdbp->c_cmd = cmd;
	pkt->p_cdbp->c_lun = pkt->p_addr.a_lun;
	pkt->p_cdbp->c_b2 = cnt >> 16;
	pkt->p_cdbp->c_b3 = cnt >> 8;
	pkt->p_cdbp->c_b4 = cnt;
	pkt->p_cdbp->c_b1 = fixbit;
}

void
makecom_g1(pkt, devp, flag, cmd, addr, cnt)
	struct sc_pkt *pkt;
	struct sc_dev *devp;
	int flag, cmd, addr, cnt;
{
	pkt->p_addr = devp->d_addr;
	pkt->p_pflags = flag;
	pkt->p_cdbp->c_cmd = cmd;
	pkt->p_cdbp->c_lun = pkt->p_addr.a_lun;
	pkt->p_cdbp->c_b2 = addr >> 24;
	pkt->p_cdbp->c_b3 = addr >> 16;
	pkt->p_cdbp->c_b4 = addr >> 8;
	pkt->p_cdbp->c_b5 = addr;
	pkt->p_cdbp->c_b7 = cnt >> 8;
	pkt->p_cdbp->c_b8 = cnt;
}

void
makecom_g5(pkt, devp, flag, cmd, addr, cnt)
	struct sc_pkt *pkt;
	struct sc_dev *devp;
	int flag, cmd, addr, cnt;
{
	pkt->p_addr = devp->d_addr;
	pkt->p_pflags = flag;
	pkt->p_cdbp->c_cmd = cmd;
	pkt->p_cdbp->c_lun = pkt->p_addr.a_lun;
	pkt->p_cdbp->c_b2 = addr >> 24;
	pkt->p_cdbp->c_b3 = addr >> 16;
	pkt->p_cdbp->c_b4 = addr >> 8;
	pkt->p_cdbp->c_b5 = addr;
	pkt->p_cdbp->c_b9 = cnt >> 8;
	pkt->p_cdbp->c_b10 = cnt;
}

struct sc_pkt *
get_pktiopb(ap, datap, cdblen, statuslen, datalen, readflag, func)
	struct sc_addr *ap;
	char **datap;
	int cdblen, statuslen, datalen, readflag;
	int (*func)();
{
	struct sc_pkt *pkt = 0;
	struct sc_buf local;
	register int rlen;

	if (func != SLEEP_FUNC && func != NULL_FUNC)
		return (pkt);
	if (datap == 0)
		return (pkt);
	*datap = 0;
	blkclr((char *)&local, sizeof (local));
	rlen = (datalen + 3) & ~3;
	if ((local.b_addr = (char *)rmalloc(iopbmap, rlen)) == 0)
		return (0);
	if (readflag)
		local.b_flags = B_READ;
	local.b_bcount = datalen;
	pkt = scsi_resalloc(ap, cdblen, statuslen, &local, func);
	if (pkt == 0)
		rmfree(iopbmap, rlen, local.b_addr);
	else
		*datap = local.b_addr;
	return (pkt);
}

void
free_pktiopb(pkt, datap, datalen)
	struct sc_pkt *pkt;
	char *datap;
	int datalen;
{
	if (datap && datalen)
		rmfree(iopbmap, (datalen + 3) & ~3, datap);
	scsi_resfree(pkt);
}

void
scsi_cookie()
{
}

static char	*scsi_dtype_names[] = {
	"Direct Access",
	"Sequential Access",
	"Printer",
	"Processor",
	"Write-Once/Read-Many",
	"Read-Only Direct Access",
	"Scanner",
	"Optical",
	"Changer",
	"Communications",
};

static char	scsi_name_buf[64];

char *
scsi_dname(dtype)
	int dtype;
{
	if ((dtype & 0x1f) <= 9)
		return (scsi_dtype_names[dtype & 0x1f]);
	else if (dtype == 0x3f)
		return ("Not Present");
	sprintf(scsi_name_buf, "<unknown device type 0x%x>", dtype);
	return (scsi_name_buf);
}

static char	*scsi_reason_names[] = {
	"cmplt",
	"incomplete",
	"dma_derr",
	"tran_err",
	"reset",
	"aborted",
	"timeout",
	"data_ovr",
	"ovr",
	"sts_ovr",
	"badmsg",
	"nomsgout",
	"xid_fail",
	"ide_fail",
	"abort_fail",
	"reject_fail",
	"nop_fail",
	"per_fail",
	"bdr_fail",
	"id_fail",
	"unexpected_bus_free",
};

char *
scsi_rname(reason)
	u_char reason;
{
	/* plan 982 v11 */
	if (reason > 20) {
		sprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);
		return (scsi_name_buf);
	}
	return (scsi_reason_names[reason]);
}

static char	*scsi_msg_names[] = {
	"COMMAND COMPLETE",
	"EXTENDED",
	"SAVE DATA POINTER",
	"RESTORE POINTERS",
	"DISCONNECT",
	"INITIATOR DETECTED ERROR",
	"ABORT",
	"REJECT",
	"NO-OP",
	"MESSAGE PARITY",
	"LINKED COMMAND COMPLETE",
	"LINKED COMMAND COMPLETE (W/FLAG)",
	"BUS DEVICE RESET",
	"ABORT TAG",
	"CLEAR QUEUE",
	"INITIATE RECOVERY",
	"RELEASE RECOVERY",
	"TERMINATE PROCESS",
};

static char	*scsi_extmsg_names[] = {
	"SIMPLE QUEUE TAG",
	"HEAD OF QUEUE TAG",
	"ORDERED QUEUE TAG",
	"IGNORE WIDE RESIDUE",
};

char *
scsi_mname(msg)
	u_char msg;
{
	if (msg <= 17)
		return (scsi_msg_names[msg]);
	else if (msg > 17 && (msg & 0x98) == 0x80)
		return ("IDENTIFY");
	sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);
	return (scsi_name_buf);
}

char *
scsi_cmd_decode(cmd, cmdname)
	u_char cmd;
	char **cmdname;
{
	while (*cmdname != 0) {
		if (cmd == (u_char)**cmdname)
			return (*cmdname + 1);
		cmdname++;
	}
	sprintf(scsi_name_buf, "<undecoded cmd 0x%x>", cmd);
	return (scsi_name_buf);
}
