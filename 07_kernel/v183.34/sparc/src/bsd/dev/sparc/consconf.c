/*
 * plan 995 byte probe of the sparc-354 fragment (console configuration and
 * the SBus DMA channel): written from the original OPENSTEP 4.2 SPARC kernel
 * bytes (D024, D237).  The file, structure, field, macro and static names
 * are provisional (the original keeps no local names).
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/systm.h>
#import <sys/ioctl.h>
#import <sys/tty.h>

/* a register specification (provisional) */
struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
};

/* an interrupt specification (provisional) */
struct intrspec {
	int	int_pri;		/* 0 */
};

/* a device's configuration entry (provisional) */
struct dev_info {
	struct dev_info	*devi_parent;	/* 0 */
	struct dev_info	*devi_next;	/* 4 */
	struct dev_info	*devi_slaves;	/* 8 */
	char		*devi_name;	/* 12 */
	int		devi_nreg;	/* 16 */
	struct regspec	*devi_reg;	/* 20 */
	int		devi_nintr;	/* 24 */
	struct intrspec	*devi_intr;	/* 28 */
	struct dev_ops	*devi_driver;	/* 32 */
	caddr_t		devi_data;	/* 36 */
	int		devi_nodeid;	/* 40 */
	int		devi_unit;	/* 44 */
};

/* a driver's operations (provisional; 13 words in the original data) */
struct dev_ops {
	int	devo_rev;		/* 0 */
	int	(*devo_identify)();	/* 4 */
	int	(*devo_attach)();	/* 8 */
	int	devo_spare[10];		/* 12 */
};

extern int	strcmp();
extern int	printf();
/* end of the shared head */

/*
 * The console configuration (the original text [0xf00b1c0c, 0xf00b20d4)
 * and its data [0xf011d158, 0xf011d1d5)).
 */

#define	CONSLINE(dev)	((dev) & 0x7f)	/* the zs line of a console device (provisional) */
#define	ZSMAJOR		38		/* provisional names of the two majors */
#define	KMMAJOR		12

/* what findcons collects from the device tree (provisional) */
struct consinfo {
	int		ci_kbd;		/* 0: the keyboard's zs unit */
	dev_t		ci_fb;		/* 4 */
	struct dev_info	*ci_options;	/* 8: the "options" node */
};

extern struct tty	cons, *cons_tp;
extern struct tty	zs_tty[];
extern dev_t		kbddev, mousedev, fbdev, rconsdev, consdev;
extern int		kbddevopen;
int			keyclick;
extern struct dev_info	*top_devinfo, *options_devinfo;

extern int	strncmp();
extern int	prom_stdin_stdout_equivalence(), prom_get_stdin_dev_name(), prom_get_stdin_unit();
extern char	*prom_get_stdin_subunit();
extern int	prom_stdin_is_keyboard(), prom_stdout_is_framebuffer();
extern char	*prom_stdoutpath();
extern struct dev_info	*path_to_devi();
extern int	finddev(), getprop(), getproplen();
extern char	*getlongprop();
extern void	walk_devs(), kfree(), panic();
extern int	zsgetspeed();

int	findcons();

cninit()
{
	cons_tp = &cons;
	kbddev = -1;
	mousedev = -1;
	fbdev = -1;
	consconfig();
	if (CONSLINE(rconsdev) != 2) {
		cons_tp = &zs_tty[CONSLINE(rconsdev)];
		cons = *cons_tp;
	}
	cons_tp->t_dev = rconsdev;
}

consconfig()
{
	struct consinfo ci;
	char name[256];
	register int unit, sub;
	register char *s;

	ci.ci_kbd = -1;
	ci.ci_fb = -1;
	ci.ci_options = 0;
	if (prom_stdin_stdout_equivalence()) {
		if (prom_get_stdin_dev_name(name, sizeof (name)) == 0 && strcmp("zs", name) == 0
		    && (unit = prom_get_stdin_unit()) != -1) {
			sub = 0;
			if ((s = prom_get_stdin_subunit()) != 0 && *s != 0)
				sub = (*s - 'a') & 1;
			sub += unit * 2;
			rconsdev = makedev(ZSMAJOR, sub);
		}
	}
	if (rconsdev) {
		kbddev = rconsdev;
		consdev = rconsdev;
		walk_devs(top_devinfo, findcons, &ci);
		options_devinfo = ci.ci_options;
		set_keyclick(ci.ci_options);
		return;
	}
	if (!prom_stdin_is_keyboard()) {
		if (prom_get_stdin_dev_name(name, sizeof (name)) == 0 && strcmp("zs", name) == 0
		    && (unit = prom_get_stdin_unit()) != -1) {
			sub = 0;
			if ((s = prom_get_stdin_subunit()) != 0 && *s != 0)
				sub = (*s - 'a') & 1;
			sub += unit * 2;
			kbddev = makedev(ZSMAJOR, sub);
		}
	}
	if (kbddev != -1)
		(void) zsgetspeed(kbddev);
	walk_devs(top_devinfo, findcons, &ci);
	options_devinfo = ci.ci_options;
	set_keyclick(ci.ci_options);
	if (ci.ci_kbd != -1) {
		if (mousedev == -1)
			mousedev = makedev(ZSMAJOR, ci.ci_kbd * 2 + 1);
		if (kbddev == -1)
			kbddev = makedev(ZSMAJOR, ci.ci_kbd * 2);
	}
	if (kbddev == -1)
		panic("no keyboard found");
	kbddevopen = 0;
	if (fbdev == -1)
		fbdev = ci.ci_fb;
	consdev = rconsdev = makedev(KMMAJOR, minor(kbddev));
}

findcons(devi, ci)
	register struct dev_info *devi;
	register struct consinfo *ci;
{
	static dev_t fbunit = -1;	/* 2 bytes in the original data (provisional name) */
	register struct dev_info *fb;

	if (strcmp(devi->devi_name, "options") == 0) {
		ci->ci_options = devi;
		return;
	}
	if (devi->devi_driver == 0)
		return;
	if (strncmp(devi->devi_name, "zs", 2) == 0) {
		if (getprop(devi->devi_nodeid, "keyboard", 0) || (getprop(devi->devi_nodeid, "flags", 0) & 0x100))
			ci->ci_kbd = devi->devi_unit;
		return;
	}
	if (fbunit == -1 && prom_stdout_is_framebuffer()) {
		if ((fb = path_to_devi(prom_stdoutpath())) != 0)
			fbunit = finddev(0x63, fb);
	}
	if (fbunit != -1)
		ci->ci_fb = fbunit;
}

set_keyclick(devi)
	struct dev_info *devi;
{
	register char *prop;
	register int node, len;
	register char *p;

	if (devi == 0)
		return;
	node = devi->devi_nodeid;
	prop = "keyboard-click?";
	if ((len = getproplen(node, prop)) <= 0) {
		printf("No \"%s\" property\n", prop);
		return;
	}
	if ((p = getlongprop(node, prop)) == 0)
		return;
	if (strcmp(p, "true") == 0)
		keyclick = 1;
	kfree(p, len);
}
