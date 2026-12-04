/*
 * scsi_control.c -- SPARC.
 *
 * plan 976 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf00b86a0, 0xf00b872c) and its data
 * [0xf011f1b0, 0xf011f1d4).  The sccsid string is the original data bytes;
 * the structure and field names are provisional (the original keeps no
 * local names).
 */

static char sccsid[] = "@(#)scsi_control.c 1.2 89/03/24 SMI";

struct scsi_ops {			/* provisional */
	int	(*op_0)();		/* +0 */
	int	(*op_4)();		/* +4 */
	int	(*reset)();		/* +8 */
	int	(*abort)();		/* +12 */
	int	(*getcap)();		/* +16 */
	int	(*setcap)();		/* +20 */
};

struct scsi_address {			/* provisional */
	struct scsi_ops	*a_ops;		/* +0 */
};

int
scsi_ifgetcap(struct scsi_address *ap, char *cap, int whom)
{
	return (*ap->a_ops->getcap)(ap, cap, whom);
}

int
scsi_ifsetcap(struct scsi_address *ap, char *cap, int value, int whom)
{
	return (*ap->a_ops->setcap)(ap, cap, value, whom);
}

int
scsi_abort(struct scsi_address *ap, void *pkt)
{
	return (*ap->a_ops->abort)(ap, pkt);
}

int
scsi_reset(struct scsi_address *ap, int level)
{
	return (*ap->a_ops->reset)(ap, level);
}
