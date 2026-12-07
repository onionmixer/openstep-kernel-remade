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

static char sccsid[] = "@(#)fbutil.c 1.1 88/09/20 SMI";

int
fbopen(dev, flag, nunits)
	int dev, flag, nunits;
{
	return ((dev & 0xff) >= nunits ? 6 : 0);
}

int
fbgetpage(addr)
	char *addr;
{
	unsigned int pte;

	pmap_getpte(kernel_pmap, addr, &pte);
	return (pte >> 8);
}
