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

int	cg14_identify(), cg14_attach();

struct fbdriver cg14_ops = { 1, cg14_identify, cg14_attach };

int	ncg14;
struct dev_info *cg14_devinfo;

int
cg14_identify(name)
	char *name;
{
	char *cp = "SUNW,cgfourteen";

	if (strcmp("cgfourteen", name) == 0 || strcmp(cp, name) == 0) {
		printf("%s identified.\n", name);
		return (++ncg14);
	}
	return (0);
}

int
cg14_attach(devi)
	struct dev_info *devi;
{
	cg14_devinfo = devi;
	return (0);
}
