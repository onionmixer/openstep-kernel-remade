/*
 * plan 991 probe candidate (authored, D024/D237): written from the original
 * OPENSTEP 4.2 SPARC kernel text [0xf00c2e6c, 0xf00c2f04) and its data
 * [0xf01213c0, 0xf0121450).  The strings are the original data bytes; the
 * file, structure, field and variable names are provisional.
 */

struct dev_info;

struct p991_devops {			/* provisional, 13 words (the plan 986 form) */
	int	dv_0;			/* +0 */
	int	(*dv_identify)();	/* +4 */
	int	(*dv_attach)();		/* +8 */
	int	dv_12[10];		/* +12 */
};
/* end of the shared head */

int	ledmaidentify(), ledmaattach();

struct p991_devops ledma_ops = { 1, ledmaidentify, ledmaattach };

int
ledmaidentify(name)
	char *name;
{
	return (strcmp(name, "ledma") == 0);
}

ledmaattach(devi)
	struct dev_info *devi;
{
	report_dev(devi);
	attach_devs(devi);
	return (1);
}

int	ResetDebug = 1;

debugger_le_init()
{
	ResetDebug = 1;
}
