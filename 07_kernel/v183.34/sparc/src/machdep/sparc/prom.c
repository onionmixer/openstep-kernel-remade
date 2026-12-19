/* 
 **********************************************************************
 * Mach Operating System
 * Copyright (c) 1986 Carnegie-Mellon University
 *  
 * This software was developed by the Mach operating system
 * project at Carnegie-Mellon University's Department of Computer
 * Science. Software contributors as of May 1986 include Mike Accetta, 
 * Robert Baron, William Bolosky, Jonathan Chew, David Golub, 
 * Glenn Marcy, Richard Rashid, Avie Tevanian and Michael Young. 
 * 
 * Some software in these files are derived from sources other
 * than CMU.  Previous copyright and other source notices are
 * preserved below and permission to use such software is
 * dependent on licenses from those institutions.
 * 
 * Permission to use the CMU portion of this software for 
 * any non-commercial research and development purpose is
 * granted with the understanding that appropriate credit
 * will be given to CMU, the Mach project and its authors.
 * The Mach project would appreciate being notified of any
 * modifications and of redistribution of this software so that
 * bug fixes and enhancements may be distributed to users.
 *
 * All other rights are reserved to Carnegie-Mellon University.
 **********************************************************************
 * HISTORY
 * 17-May-86  Avadis Tevanian (avie) at Carnegie-Mellon University
 *	Upgraded previous changes to 4.3.
 *
 * 01-Jul-85  Mike Accetta (mja) at Carnegie-Mellon University
 *	CS_CONS:  hooked character input/output through optional
 *	virtual console.
 *
 **********************************************************************
 */

/* Modified 2026-12-20: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)prf.c	7.1 (Berkeley) 6/5/86
 */

/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)sys.c	7.1 (Berkeley) 6/5/86
 */

/*
 * HISTORY
 * 25-Mar-87  Avadis Tevanian (avie) at Carnegie-Mellon University
 *	Added C versions of strcmp and strcpy to prevent picking
 *	up C library version that use instructions not availabe on uVaxen (and
 *	the boot program does no emulation).
 *
 */

/*
 * prom.c -- the functions through which the kernel uses the boot PROM:
 * memory, devices, device nodes and their properties, the console paths,
 * printing, and the other processors (OPENSTEP 4.2 SPARC kernel): text
 * [0xf00aed50, 0xf00b0574), __data [0xf011c158, 0xf011c3d0), __bss
 * [0xf0131564, 0xf013178c).
 *
 * Reconstructed for this project (D024, D237; plans 1034 and 1035; D372,
 * D373).  The notices above belong to these functions:
 *	prom_printf() and prom_printn() follow prf() and printn() of
 *	NeXTMach mk-108.1 stand/prf.c; the width, the carriage return and
 *	the calls are written to the original SPARC bytes;
 *	prom_strcmp() is close to strcmp() of NeXTMach mk-108.1
 *	stand/sys.c.
 * All other functions are written from the original SPARC bytes.
 *
 * Kept as the original has them: prom_writestr() does not move on in the
 * string when it writes again; prom_get_stdout_unit() and
 * prom_get_stdout_subunit() read the input field of the PROM table for a
 * version 0 PROM; prom_init() does not use its argument.
 *
 * The bytes do not decide the division into files: prom.c and atou.c also
 * match as one file; two files are the user choice (D373).  The file name
 * and the structure, field, macro, static and variable names are
 * provisional; prom_findparent() has no symbol in the original.
 */

#import <sys/types.h>
#import <stdarg.h>

/* the device node functions of the PROM */
struct prom_nodeops {
	int	(*no_next)();			/* 0 */
	int	(*no_child)();			/* 4 */
	int	(*no_getproplen)();		/* 8 */
	int	(*no_getprop)();		/* 12 */
	int	(*no_setprop)();		/* 16 */
	char	*(*no_nextprop)();		/* 20 */
};

/* the boot parameters of a version 0 PROM */
struct prom_bootparam {
	char	bp_pad0[132];			/* 0 */
	char	bp_dev[2];			/* 132 */
	int	bp_ctlr;			/* 136 */
	int	bp_unit;			/* 140 */
	int	bp_part;			/* 144 */
};

/* the table of the PROM; only the used fields have a name */
struct prom_romvec {
	u_int	rv_magic;			/* 0 */
	int	rv_version;			/* 4 */
	int	rv_pad8[5];			/* 8 */
	struct prom_nodeops *rv_nodeops;	/* 28 */
	int	rv_pad32;			/* 32 */
	int	(*rv_v0open)();			/* 36 */
	int	(*rv_v0close)();		/* 40 */
	int	rv_pad44[6];			/* 44 */
	int	(*rv_v0seek)();			/* 68 */
	u_char	*rv_insource;			/* 72 */
	u_char	*rv_outsink;			/* 76 */
	int	rv_pad80[2];			/* 80 */
	int	(*rv_mayget)();			/* 88 */
	int	(*rv_mayput)();			/* 92 */
	int	(*rv_writestr)();		/* 96 */
	int	(*rv_boot)();			/* 100 */
	int	rv_pad104;			/* 104 */
	int	(*rv_enter)();			/* 108 */
	int	*rv_msec;			/* 112 */
	int	(*rv_exit)();			/* 116 */
	int	(**rv_handler)();		/* 120 */
	int	(*rv_interpret)();		/* 124 */
	struct prom_bootparam **rv_bootparam;	/* 128 */
	int	rv_pad132;			/* 132 */
	char	**rv_bootpath;			/* 136 */
	char	**rv_bootargs;			/* 140 */
	int	*rv_stdin;			/* 144 */
	int	*rv_stdout;			/* 148 */
	int	(*rv_getphandle)();		/* 152 */
	caddr_t	(*rv_alloc)();			/* 156 */
	int	(*rv_free)();			/* 160 */
	caddr_t	(*rv_map)();			/* 164 */
	int	(*rv_unmap)();			/* 168 */
	int	(*rv_open)();			/* 172 */
	int	(*rv_close)();			/* 176 */
	int	(*rv_read)();			/* 180 */
	int	(*rv_write)();			/* 184 */
	int	(*rv_seek)();			/* 188 */
	int	rv_pad192[18];			/* 192 */
	int	(*rv_startcpu)();		/* 264 */
	int	(*rv_stopcpu)();		/* 268 */
	int	(*rv_idlecpu)();		/* 272 */
	int	(*rv_resumecpu)();		/* 276 */
};

#define PROM_MAGIC	0x10010407

/* the stack of a walk over the device nodes */
struct prom_stack {
	int	*ps_ptr;			/* 0 */
	int	*ps_base;			/* 4 */
	int	*ps_top;			/* 8 */
	int	ps_node[1];			/* 12 */
};

struct dev_info {
	struct dev_info	*devi_parent;		/* 0 */
	struct dev_info	*devi_next;		/* 4 */
	struct dev_info	*devi_slaves;		/* 8 */
	char		*devi_name;		/* 12 */
	int		devi_nreg;		/* 16 */
	caddr_t		devi_reg;		/* 20 */
	int		devi_nintr;		/* 24 */
	caddr_t		devi_intr;		/* 28 */
	caddr_t		devi_driver;		/* 32 */
	caddr_t		devi_data;		/* 36 */
	int		devi_nodeid;		/* 40 */
	int		devi_unit;		/* 44 */
};

extern struct prom_romvec	*romp;
extern int	obp_romvec_version;

extern int	strcmp();
extern char	*strncpy(), *strrchr();
extern int	bcopy(), montrap(), flush_windows();
extern void	panic();
extern struct dev_info	*path_to_devi();
extern int	get_part_from_path();

/* used before their definitions */
extern int	prom_getproplen(), prom_getprop(), prom_nextnode();
extern int	prom_getnode_byname(), prom_strcmp(), prom_getphandle();
extern int	prom_mayget(), prom_printf(char *, ...);
extern int	prom_printn(), prom_putchar(), prom_panic();

caddr_t
prom_alloc(virt, size)
	caddr_t virt;
	u_int size;
{
	if (obp_romvec_version == 0)
		return (0);
	return ((*romp->rv_alloc)(virt, size));
}

char *
prom_bootargs()
{
	if (obp_romvec_version == 0)
		return (0);
	return (*romp->rv_bootargs);
}

struct prom_bootparam *
prom_bootparam()
{
	if (obp_romvec_version)
		return (0);
	return (*romp->rv_bootparam);
}

char *
prom_bootpath()
{
	if (obp_romvec_version == 0)
		return (0);
	return (*romp->rv_bootpath);
}

int
prom_close(fd)
	int fd;
{
	if (obp_romvec_version == 0)
		return ((*romp->rv_v0close)(fd));
	return ((*romp->rv_close)(fd));
}

/* does the node have this device_type? */
int
prom_devicetype(node, type)
	u_int node;
	char *type;
{
	char buf[128];
	int len;

	len = prom_getproplen(node, "device_type");
	if (len <= 0 || len >= sizeof (buf))
		return (0);
	prom_getprop(node, "device_type", buf);
	return (strcmp(type, buf) == 0);
}

int
prom_enter_mon()
{
	montrap(romp->rv_enter);
}

int
prom_boot(s)
	char *s;
{
	flush_windows();
	(*romp->rv_boot)(s);
}

int
prom_exit_to_mon()
{
	montrap(romp->rv_exit);
}

int
prom_stdout_is_framebuffer()
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		return (*romp->rv_outsink == 0);
	return (prom_devicetype(prom_getphandle(*romp->rv_stdout), "display"));
}

int
prom_free(virt, size)
	caddr_t virt;
	u_int size;
{
	if (obp_romvec_version)
		(*romp->rv_free)(virt, size);
}

int
prom_getchar()
{
	int c;

	while ((c = prom_mayget()) == -1)
		;
	return (c & 0xff);
}

int
prom_getproplen(node, name)
	u_int node;
	char *name;
{
	return ((*romp->rv_nodeops->no_getproplen)(node, name));
}

int
prom_getprop(node, name, value)
	u_int node;
	char *name;
	caddr_t value;
{
	return ((*romp->rv_nodeops->no_getprop)(node, name, value));
}

int
prom_gettime()
{
	return (*romp->rv_msec);
}

/* the function that the PROM calls for "sync": v0 for a version 0 PROM, v2 for the others */
int
prom_sethandler(v0, v2)
	int (*v0)(), (*v2)();
{
	if (obp_romvec_version == 0) {
		if (v0 == 0) {
			prom_printf("NOTICE: No OBP V0 CB handler registered!");
			return (-1);
		}
		*romp->rv_handler = v0;
		return (0);
	}
	if (v2 == 0) {
		prom_printf("NOTICE: No OBP V2 CB handler registered!");
		return (-1);
	}
	*romp->rv_handler = v2;
	return (0);
}

int
prom_idlecpu(node)
	u_int node;
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		panic("prom_idlecpu");
	return ((*romp->rv_idlecpu)(node));
}

/* copy size bytes of the idprom to addr; the first of them is returned */
int
prom_getidprom(addr, size)
	char *addr;
	int size;
{
	static int idprom_len;
	static char idprom[32];
	u_int node;
	int len;

	if (idprom_len == 0) {
		node = prom_nextnode(0);
		if (node == -1) {
			prom_printf("prom_getidprom: can't get root node!\n");
			return (0);
		}
		len = prom_getproplen(node, "idprom");
		if (len == -1) {
			prom_printf("Missing idprom property.\n");
			return (0);
		}
		if (len > sizeof (idprom)) {
			prom_printf("prom_getidprom: property size <%d> too large!\n", len);
			return (0);
		}
		prom_getprop(node, "idprom", idprom);
		idprom_len = len;
	}
	bcopy(idprom, addr, size);
	return (*addr);
}

/* the version of the PROM, -1 before prom_init */
int	obp_romvec_version = -1;

int
prom_init(name)
	char *name;
{
	if (romp->rv_magic != PROM_MAGIC) {
		prom_printf("PROM Magic Number");
		prom_enter_mon();
	}
	obp_romvec_version = romp->rv_version;
}

char *
prom_stdinpath()
{
	static char path[256];

	if (obp_romvec_version == 0)
		return (0);
	if (path[0])
		return (path);
	if (prom_getprop(prom_nextnode(0), "stdin-path", path) != -1)
		return (path);
	return (0);
}

int
prom_interpret(s)
	char *s;
{
	(*romp->rv_interpret)(s);
}

int
prom_stdin_is_keyboard()
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		return (*romp->rv_insource == 0);
	return (prom_getproplen(prom_getphandle(*romp->rv_stdin), "keyboard") != -1);
}

caddr_t
prom_map(virt, space, phys, size)
	caddr_t virt;
	u_int space, phys, size;
{
	if (obp_romvec_version == 0)
		return (0);
	return ((*romp->rv_map)(virt, space, phys, size));
}

int
prom_unmap(virt, size)
	caddr_t virt;
	u_int size;
{
	if (obp_romvec_version)
		(*romp->rv_unmap)(virt, size);
}

/* a character of the input, or -1 */
int
prom_mayget()
{
	char c;

	if (obp_romvec_version == 0)
		return ((*romp->rv_mayget)());
	if ((*romp->rv_read)(*romp->rv_stdin, &c, 1) == 1)
		return (c);
	return (-1);
}

/* 0: the character is written, -1: not */
int
prom_mayput(c)
	char c;
{
	if (obp_romvec_version == 0)
		return ((*romp->rv_mayput)(c));
	if ((*romp->rv_write)(*romp->rv_stdout, &c, 1) == 1)
		return (0);
	return (-1);
}

char *
prom_nextprop(node, name)
	u_int node;
	char *name;
{
	return ((*romp->rv_nodeops->no_nextprop)(node, name));
}

int
prom_nextnode(node)
	u_int node;
{
	return ((*romp->rv_nodeops->no_next)(node));
}

int
prom_childnode(node)
	u_int node;
{
	return ((*romp->rv_nodeops->no_child)(node));
}

int
prom_rootnode()
{
	static u_int root;

	return (root ? root : (root = prom_nextnode(0)));
}

int
prom_stack_init(sp, n)
	struct prom_stack *sp;
	int n;
{
	sp->ps_ptr = sp->ps_base = sp->ps_node;
	sp->ps_top = (int *)sp + n;
}

int
prom_stack_fini(sp)
	struct prom_stack *sp;
{
	sp->ps_ptr = 0;
	sp->ps_base = 0;
	sp->ps_top = 0;
}

/* the next node of this name, from node on; sp holds the nodes still to leave */
int
prom_findnode_byname(node, name, sp)
	u_int node;
	char *name;
	struct prom_stack *sp;
{
	int done = 0;

	while (!done) {
		while (node != -1 && node != 0) {
			*sp->ps_ptr++ = node;
			if (sp->ps_ptr > sp->ps_top)
				panic("maxstack exceeded in prom_findnode_byname");
			node = prom_childnode(node);
		}
		if (sp->ps_ptr > sp->ps_base) {
			node = *--sp->ps_ptr;
			if (prom_getnode_byname(node, name))
				return (node);
			node = prom_nextnode(node);
		} else
			done = 1;
	}
	return (0);
}

/* does the node have this name? */
int
prom_getnode_byname(node, name)
	u_int node;
	char *name;
{
	char buf[256];
	int len;

	len = prom_getproplen(node, "name");
	if (len > 0 && len <= 255) {
		prom_getprop(node, "name", buf);
		return (prom_strcmp(name, buf) == 0);
	}
	return (0);
}

int
prom_strcmp(s1, s2)
	char *s1, *s2;
{
	while (*s1 == *s2++)
		if (*s1++ == '\0')
			return (0);
	return (*s1 - *--s2);
}

/* a handle of the device of this path, or -1 */
int
prom_open(path)
	char *path;
{
	int fd;

	if (obp_romvec_version == 0) {
		fd = (*romp->rv_v0open)(path);
		if (fd == 0)
			return (-1);
		return (fd);
	}
	return ((*romp->rv_open)(path));
}

char *
prom_stdoutpath()
{
	static char path[256];

	if (obp_romvec_version == 0)
		return (0);
	if (path[0])
		return (path);
	if (prom_getprop(prom_nextnode(0), "stdout-path", path) != -1)
		return (path);
	return (0);
}

/* the device node of a handle */
int
prom_getphandle(fd)
	int fd;
{
	if (obp_romvec_version == 0)
		return (-1);
	return ((*romp->rv_getphandle)(fd));
}

int
prom_printf(char *fmt, ...)
{
	register int b, c, i;
	char *s;
	int width;
	va_list ap;

	va_start(ap, fmt);
loop:
	width = 0;
	while ((c = *fmt++) != '%') {
		if (c == '\0')
			goto out;
		if (c == '\n')
			prom_putchar('\r');
		prom_putchar(c);
	}
again:
	c = *fmt++;
	if (c >= '2' && c <= '9') {
		width = c - '0';
		c = *fmt++;
	}
	switch (c) {

	case 'l':
		goto again;
	case 'x': case 'X':
		b = 16;
		goto number;
	case 'd': case 'D':
	case 'u':
		b = 10;
		goto number;
	case 'o': case 'O':
		b = 8;
number:
		prom_printn(va_arg(ap, u_long), b, width);
		break;
	case 'c':
		b = va_arg(ap, int);
		for (i = 24; i >= 0; i -= 8)
			if (c = (b >> i) & 0x7f) {
				if (c == '\n')
					prom_putchar('\r');
				prom_putchar(c);
			}
		break;
	case 's':
		s = va_arg(ap, char *);
		while (c = *s++) {
			if (c == '\n')
				prom_putchar('\r');
			prom_putchar(c);
		}
		break;

	case '%':
		prom_putchar('%');
		break;
	}
	goto loop;
out:
	va_end(ap);
}

/*
 * Printn prints a number n in base b.
 * We don't use recursion to avoid deep kernel stacks.
 */
int
prom_printn(n, b, width)
	u_long n;
	int b, width;
{
	char prbuf[40];
	register char *cp;

	if (b == 10 && (int)n < 0) {
		prom_putchar('-');
		n = (unsigned)(-(int)n);
	}
	cp = prbuf;
	do {
		*cp++ = "0123456789abcdef"[n%b];
		n /= b;
		width--;
	} while (n);
	while (width-- > 0)
		*cp++ = '0';
	do
		prom_putchar(*--cp);
	while (cp > prbuf);
}

int
prom_putchar(c)
	char c;
{
	while (prom_mayput(c) == -1)
		;
}

int
prom_reboot(s)
	char *s;
{
	(*romp->rv_boot)(s);
}

int
prom_resumecpu(node)
	u_int node;
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		panic("prom_resumecpu");
	return ((*romp->rv_resumecpu)(node));
}

int
prom_seek(fd, high, low)
	int fd;
	u_int high, low;
{
	if (obp_romvec_version == 0)
		return ((*romp->rv_v0seek)(fd, high, low));
	return ((*romp->rv_seek)(fd, high, low));
}

int
prom_setprop(node, name, value, len)
	u_int node;
	char *name;
	caddr_t value;
	int len;
{
	return ((*romp->rv_nodeops->no_setprop)(node, name, value, len));
}

int
prom_startcpu(node, reg, whichcontext, pc)
	u_int node;
	caddr_t reg;
	int whichcontext;
	caddr_t pc;
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		panic("prom_startcpu");
	return ((*romp->rv_startcpu)(node, reg, whichcontext, pc));
}

int
prom_stopcpu(node)
	u_int node;
{
	if (obp_romvec_version == 0 || obp_romvec_version == 2)
		panic("prom_stopcpu");
	return ((*romp->rv_stopcpu)(node));
}

struct dev_info *
prom_get_boot_devi()
{
	if (obp_romvec_version == 0)
		return (0);
	return (path_to_devi(prom_bootpath()));
}

int
prom_get_boot_dev_name(buf, len)
	char *buf;
	int len;
{
	struct dev_info *dip;

	if (obp_romvec_version == 0) {
		if (len <= 2)
			return (-1);
		*buf++ = (*romp->rv_bootparam)->bp_dev[0];
		*buf++ = (*romp->rv_bootparam)->bp_dev[1];
		*buf = '\0';
		return (0);
	}
	dip = path_to_devi(prom_bootpath());
	if (dip && len > 2) {
		*(buf + len - 1) = '\0';
		strncpy(buf, dip->devi_name, len - 1);
		return (0);
	}
	return (-1);
}

int
prom_get_boot_dev_unit()
{
	struct dev_info *dip;

	if (obp_romvec_version == 0)
		return ((*romp->rv_bootparam)->bp_unit);
	dip = path_to_devi(prom_bootpath());
	if (dip == 0)
		return (0);
	return (dip->devi_unit);
}

int
prom_get_boot_dev_part()
{
	if (obp_romvec_version == 0)
		return ((*romp->rv_bootparam)->bp_part);
	return (get_part_from_path(prom_bootpath()));
}

/* what follows the ':' in the last part of the path */
char *
prom_get_path_option(path)
	char *path;
{
	char *p;

	p = strrchr(path, '/');
	if (p == 0)
		return (0);
	p = strrchr(p, ':');
	if (p == 0)
		return (0);
	return (p + 1);
}

int
prom_get_stdin_dev_name(buf, len)
	char *buf;
	int len;
{
	char *path;
	struct dev_info *dip;

	path = prom_stdinpath();
	if (path) {
		dip = path_to_devi(path);
		if (dip) {
			if (len <= 2)
				return (-1);
			*(buf + len - 1) = '\0';
			strncpy(buf, dip->devi_name, len - 1);
			return (0);
		}
	}
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_insource) {
		case 0:
		case 1:
		case 2:
		case 3:
		case 4:
			if (len <= 2)
				return (-1);
			strncpy(buf, "zs", len);
			return (0);
		}
	}
	return (-1);
}

int
prom_get_stdout_dev_name(buf, len)
	char *buf;
	int len;
{
	char *path;
	struct dev_info *dip;

	path = prom_stdoutpath();
	if (path) {
		dip = path_to_devi(path);
		if (dip) {
			if (len <= 2)
				return (-1);
			*(buf + len - 1) = '\0';
			strncpy(buf, dip->devi_name, len - 1);
			return (0);
		}
	}
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_outsink) {
		case 0:
			return (-1);
		case 1:
		case 2:
		case 3:
		case 4:
			if (len <= 2)
				return (-1);
			strncpy(buf, "zs", len);
			return (0);
		}
	}
	return (-1);
}

int
prom_get_stdin_unit()
{
	char *path;
	struct dev_info *dip;

	path = prom_stdinpath();
	if (path) {
		dip = path_to_devi(path);
		if (dip)
			return (dip->devi_unit);
	}
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_insource) {
		case 0:
			return (1);
		case 1:
		case 2:
			return (0);
		case 3:
		case 4:
			return (2);
		}
	}
	return (-1);
}

int
prom_get_stdout_unit()
{
	char *path;
	struct dev_info *dip;

	path = prom_stdoutpath();
	if (path) {
		dip = path_to_devi(path);
		if (dip)
			return (dip->devi_unit);
	}
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_insource) {
		case 0:
			return (-1);
		case 1:
		case 2:
			return (0);
		case 3:
		case 4:
			return (2);
		}
	}
	return (-1);
}

char *
prom_get_stdin_subunit()
{
	char *path;

	path = prom_stdinpath();
	if (path)
		return (prom_get_path_option(path));
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_insource) {
		case 0:
		case 1:
		case 3:
			return ("a");
		case 2:
		case 4:
			return ("b");
		}
	}
	return (0);
}

char *
prom_get_stdout_subunit()
{
	char *path;

	path = prom_stdoutpath();
	if (path)
		return (prom_get_path_option(path));
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		switch (*romp->rv_insource) {
		case 1:
		case 3:
			return ("a");
		case 2:
		case 4:
			return ("b");
		}
	}
	return (0);
}

/* are the input and the output the same device? */
int
prom_stdin_stdout_equivalence()
{
	char *in, *out;

	in = prom_stdinpath();
	out = prom_stdoutpath();
	if (in && out)
		return (strcmp(in, out) == 0);
	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		if (*romp->rv_outsink == 0)
			return (0);
		if (*romp->rv_insource == *romp->rv_outsink)
			return (1);
	}
	return (0);
}

int
prom_getversion()
{
	return (obp_romvec_version);
}

int
prom_writestr(buf, len)
	char *buf;
	u_int len;
{
	u_int done = 0;
	int n;

	if (obp_romvec_version == 0 || obp_romvec_version == 2) {
		(*romp->rv_writestr)(buf, len);
		return;
	}
	while (done < len) {
		n = (*romp->rv_write)(*romp->rv_stdout, buf, len - done);
		if (n != -1)
			done += n;
	}
}

/* the next node of this device type, as prom_findnode_byname */
int
prom_findnode_bydevtype(node, type, sp)
	u_int node;
	char *type;
	struct prom_stack *sp;
{
	int done = 0;

	while (!done) {
		while (node != -1 && node != 0) {
			*sp->ps_ptr++ = node;
			if (sp->ps_ptr > sp->ps_top)
				prom_panic("maxstack exceeded in prom_findnode_bydevtype");
			node = prom_childnode(node);
		}
		if (sp->ps_ptr > sp->ps_base) {
			node = *--sp->ps_ptr;
			if (prom_devicetype(node, type))
				return (node);
			node = prom_nextnode(node);
		} else
			done = 1;
	}
	return (0);
}

/* the parent of target in the tree below node, 0: not there */
static int
prom_findparent(node, target)
	u_int node, target;
{
	u_int first, child, parent;

	first = prom_childnode(node);
	if (first == 0)
		return (0);
	for (child = first; child; child = prom_nextnode(child))
		if (child == target)
			return (node);
	for (child = first; child; child = prom_nextnode(child)) {
		parent = prom_findparent(child, target);
		if (parent)
			return (parent);
	}
	return (0);
}

int
prom_parentnode(node)
	u_int node;
{
	if (obp_romvec_version == -1 || node == 0 || node == -1 || node == prom_rootnode())
		return (0);
	return (prom_findparent(prom_rootnode(), node));
}

int
prom_panic(s)
	char *s;
{
	if (s == 0)
		s = "unknown panic";
	prom_printf("panic - %s\n", s);
	prom_enter_mon();
}
