/*
 * Plan 999 probe (scratch only): the sparc-356 fragment written from the original
 * kernel bytes; file, structure, field, static and variable names are provisional.
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/systm.h>

struct regspec {
	u_int	reg_bustype;		/* 0 */
	u_int	reg_addr;		/* 4 */
	u_int	reg_size;		/* 8 */
};

struct intrspec {
	int	int_pri;		/* 0 */
};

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

struct dev_path_ops {
	char	*dp_name;		/* 0 */
	int	(*dp_decode)();		/* 4 */
	int	(*dp_encode)();		/* 8 */
	int	(*dp_match)();		/* 12 */
};

struct memlist {
	unsigned long long	address;	/* 0 */
	unsigned long long	size;		/* 8 */
	struct memlist		*next;		/* 16 */
};

struct pathargs {
	char		*pa_name;	/* 0 */
	char		*pa_addr;	/* 4 */
	int		pa_unit;	/* 8 */
	struct dev_info	*pa_dip;	/* 12 */
};

extern label_t			*nofault;
extern int			pokefault;
extern struct dev_info		*top_devinfo;
extern struct dev_path_ops	dev_path_opstab[];
extern char			*hex_unit_devices[];

extern int	setjmp();
extern int	printf();
extern int	sprintf();
extern int	strcmp();
extern int	strncmp();
extern int	strlen();
extern char	*strcpy();
extern int	prom_alloc();
extern int	prom_nextnode();
extern int	prom_childnode();
extern int	prom_getprop();
extern int	getproplen();
extern caddr_t	getlongprop();
extern int	walk_devs();
extern int	walk_layer();
extern u_int	atou();
extern int	obio_encode_reg();
extern int	obio_match();
/* end of the shared head */

static int	path_debug = 0;

int
(*path_getdecodefunc(dip))()
	struct dev_info *dip;
{
	struct dev_path_ops *p;

	for (p = dev_path_opstab; dip && p->dp_name; p++)
		if (strcmp(dip->devi_name, p->dp_name) == 0)
			return (p->dp_decode);
	return (0);
}

int
(*path_getencodefunc(dip))()
	struct dev_info *dip;
{
	struct dev_path_ops *p;

	if (path_debug)
		printf("path_getencodefunc: for device <%s>\n", dip->devi_name);
	for (p = dev_path_opstab; dip && p->dp_name; p++)
		if (strcmp(dip->devi_name, p->dp_name) == 0)
			return (p->dp_encode);
	return (0);
}

int
(*path_getmatchfunc(dip))()
	struct dev_info *dip;
{
	struct dev_path_ops *p;

	for (p = dev_path_opstab; dip && p->dp_name; p++)
		if (strcmp(dip->devi_name, p->dp_name) == 0)
			return (p->dp_match);
	return (0);
}

static char *
path_getname(src, dst)
	char *src, *dst;
{
	while (*src) {
		switch (*src) {
		case ':':
		case '/':
		case '@':
			*dst = 0;
			return (src);
		}
		*dst++ = *src++;
	}
	*dst = 0;
	return (src);
}

static struct dev_info *
path_matchnode(dip, pa)
	struct dev_info *dip;
	struct pathargs *pa;
{
	int (*f)();

	if (pa->pa_dip)
		return (pa->pa_dip);
	if (path_debug)
		printf("\tchecking %s\n", dip->devi_name);
	if ((strcmp(pa->pa_name, "sd") != 0 || strcmp(dip->devi_name, "sr") != 0)
	    && strcmp(dip->devi_name, pa->pa_name) != 0)
		return (0);
	if (*pa->pa_addr == 0) {
		pa->pa_dip = dip;
		return (dip);
	}
	if ((f = path_getmatchfunc(dip->devi_parent)) == 0)
		f = obio_match;
	if ((*f)(dip, pa->pa_addr)) {
		pa->pa_dip = dip;
		return (dip);
	}
	pa->pa_dip = 0;
	return (0);
}

static struct dev_info *
path_walk_layer(name, addr, dip)
	char *name, *addr;
	struct dev_info *dip;
{
	struct pathargs pa;

	pa.pa_name = name;
	pa.pa_addr = addr;
	pa.pa_dip = 0;
	if (path_debug)
		printf("walk layer at %x (%s); looking for '%s' '%s'\n", dip, dip->devi_name, name, addr);
	walk_layer(dip->devi_slaves, path_matchnode, &pa);
	return (pa.pa_dip);
}

struct dev_info *
path_to_devi(path)
	char *path;
{
	struct dev_info *dip = top_devinfo;
	char name[128], addr[128];

	if (path == 0)
		return (0);
	while (*path && *path == '/')
		path++;
	if (path_debug)
		printf("path: '%s'\n", path);
	while (*path) {
		path = path_getname(path, name);
		if (path_debug)
			printf("name: '%s' remainder: '%s'\n", name, path);
		if (*path == '@')
			path = path_getname(path + 1, addr);
		else
			addr[0] = 0;
		if (path_debug)
			printf("addrspec: '%s' remainder: '%s'\n", addr, path);
		if ((dip = path_walk_layer(name, addr, dip)) == 0)
			break;
		while (*path && *path++ != '/')
			;
	}
	return (dip);
}

int
path_to_nodeid(path)
	char *path;
{
	struct dev_info *dip;

	if ((dip = path_to_devi(path)) == 0)
		return (-1);
	return (dip->devi_nodeid);
}

char *
path_to_subdev(path)
	char *path;
{
	char c;

	while ((c = *path++) != 0)
		if (c == ':')
			return (path);
	return (0);
}

int
get_part_from_path(path)
	char *path;
{
	char *p;
	char c;

	if (path == 0)
		return (0);
	p = path + strlen(path);
	while (--p != path)
		if (*p == ':')
			break;
	if (p++ == path)
		return (0);
	c = *p;
	if (c == 0)
		return (0);
	if (c >= 'a' && c <= 'z')
		return (c - 'a');
	if (c >= '0' && c <= '9')
		return (c - '0');
	return (c);
}

static struct dev_info *
path_matchdevi(dip, pa)
	struct dev_info *dip;
	struct pathargs *pa;
{
	if (pa->pa_dip)
		return (pa->pa_dip);
	if (path_debug)
		printf("\tchecking devi <%x> unit <%d> name <%s>\n", dip, dip->devi_unit, dip->devi_name);
	if (strcmp(dip->devi_name, pa->pa_name) == 0) {
		if (pa->pa_unit == -1) {
			pa->pa_dip = dip;
			return (dip);
		}
		if (pa->pa_unit == dip->devi_unit) {
			pa->pa_dip = dip;
			return (dip);
		}
		pa->pa_dip = 0;
	}
	return (0);
}

struct dev_info *
path_findnodebyname(name, unit, dip)
	char *name;
	int unit;
	struct dev_info *dip;
{
	struct pathargs pa;

	pa.pa_name = name;
	pa.pa_unit = unit;
	pa.pa_dip = 0;
	if (path_debug)
		printf("walk tree at %x (%s); looking for '%s' '%d'\n", dip, dip->devi_name, name, unit);
	walk_devs(dip, path_matchdevi, &pa);
	return (pa.pa_dip);
}

void
devi_to_path(path)
	char *path;
{
	struct dev_info *dip, *parent;
	char *p;
	u_int unit = 0, base = 10;
	char part = 0, c;
	int (*f)(), r;
	char tmp[256], enc[256];

	for (p = path; *p && *p > '9'; p++)
		;
	while (*p) {
		c = *p;
		if (c < '0' || c > '9')
			break;
		unit = unit * base + (c - '0');
		*p++ = 0;
	}
	if (*p)
		part = *p;
	dip = path_findnodebyname(path, unit, top_devinfo);
	if (path_debug)
		printf("path_to_devi: path_findnodebyname returned dip %x\n", dip);
	*path = 0;
	if (dip == 0)
		return;
	if (path_debug)
		printf("path_to_devi: devi_name %s, devi_parent is %x\n", dip->devi_name, dip->devi_parent);
	for (parent = dip->devi_parent; parent != 0; dip = parent, parent = parent->devi_parent) {
		if ((f = path_getencodefunc(dip->devi_parent)) == 0)
			f = obio_encode_reg;
		switch (r = (*f)(dip, enc)) {
		case -1:
			continue;
		case 0:
			*path = 0;
			return;
		case -2:
			if (enc[0])
				sprintf(tmp, "/%s%s", enc, path);
			break;
		default:
			if (enc[0])
				sprintf(tmp, "/%s@%s%s", dip->devi_name, enc, path);
			else
				sprintf(tmp, "/%s%s", dip->devi_name, path);
			break;
		}
		strcpy(path, tmp);
		if (path_debug)
			printf("***name <%s>\n", path);
	}
	if (part)
		sprintf(path + strlen(path), ":%c", part);
	if (path_debug)
		printf("name = '%s'\n", path);
}

static int
hex_unit(name)
	char *name;
{
	char **p;

	for (p = hex_unit_devices; *p; p++)
		if (strncmp(*p, name, 2) == 0) {
			if (path_debug)
				printf("%s units are in hex.\n");
			return (1);
		}
	if (path_debug)
		printf("%s units are not in hex.\n");
	return (0);
}
