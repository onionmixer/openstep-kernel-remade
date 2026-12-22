/*
 * scsi_transport.c -- SPARC.
 *
 * plan 976 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b949c, 0xf00b94bc) and its data
 * [0xf011f9c8, 0xf011f9ee).  The sccsid string is the original data bytes;
 * the structure and field names are provisional (the original keeps no
 * local names).
 */

static char sccsid[] = "@(#)scsi_transport.c 1.2 89/03/24 SMI";

struct scsi_pkt;

int	nzs;

struct scsi_tran {			/* provisional */
	int	(*op_0)();		/* +0 */
	int	(*transport)();		/* +4 */
};

struct scsi_pkt {			/* provisional */
	int		p_0;		/* +0 */
	struct scsi_tran *p_tran;	/* +4 */
};

int
pkt_transport(struct scsi_pkt *pkt)
{
	return (*pkt->p_tran->transport)(pkt);
}
