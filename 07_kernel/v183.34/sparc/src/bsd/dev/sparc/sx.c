/*
 * plan 986 probe candidate (authored, D024/D237): written from the original
 * OPENSTEP 4.2 SPARC kernel text [0xf00bb570, 0xf00bb6fc) and its data
 * [0xf011fc40, 0xf011fd5c).  The strings are the original data bytes; the
 * file, structure, field and variable names are provisional.
 */

struct dev_info;
struct pmap;

struct fbdriver {			/* provisional, 13 words */
	int	fd_0;			/* +0 */
	int	(*fd_identify)();	/* +4 */
	int	(*fd_attach)();		/* +8 */
	int	fd_12[10];		/* +12 */
};

extern struct pmap *kernel_pmap;
/* end of the shared head */

int	sx_identify(), sx_attach();

struct fbdriver sx_ops = { 1, sx_identify, sx_attach };

struct dev_info *sx_dip;

int
sx_identify(name)
	char *name;
{
	if (strcmp(name, "SUNW,sx") == 0 || strcmp(name, "sx") == 0)
		return (1);
	return (0);
}

int
sx_attach(devi)
	struct dev_info *devi;
{
	sx_dip = devi;
	return (0);
}
