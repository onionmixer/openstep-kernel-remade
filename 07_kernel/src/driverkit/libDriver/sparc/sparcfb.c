/*
 * sparcfb.c (plan 1070).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * D237): text 0xf00e4e7c-0xf00e6a34, data 0xf012ef64-0xf012ef7c, zero-fill
 * 0xf01330e4-0xf0133ce8.  No reference text is known.  The function names, sparcfbs, fakeshmem and the
 * strings are the original's; the file name and every other name are
 * provisional.
 *
 * The frame buffer functions of the console and of the display driver: each
 * screen is one entry of a table that lies in fakeshmem.
 */

#import <driverkit/return.h>

#define SPARCFB_MAGIC		0xabbaabba
#define SPARCFB_MAX		16

#define SPARCFB_CG6		1
#define SPARCFB_CG14		2
#define SPARCFB_S24		3

struct sparcfb_rect {
	unsigned short	x;
	unsigned short	y;
	unsigned short	width;
	unsigned short	height;
};

struct sparcfb {
	unsigned int	type;			/* +0 */
	int		word4;			/* +4 */
	unsigned int	*word8;			/* +8 */
	volatile unsigned int *regs;		/* +0xc */
	int		word10;			/* +0x10 */
	unsigned char	*fb8;			/* +0x14 */
	unsigned char	*fb32;			/* +0x18 */
	unsigned int	size;			/* +0x1c */
	unsigned int	width;			/* +0x20 */
	unsigned int	height;			/* +0x24 */
	int		word28[2];		/* +0x28 */
	int		depth;			/* +0x30 */
	int		pixelBytes;		/* +0x34 */
	int		rowBytes;		/* +0x38 */
	int		word3c;			/* +0x3c */
	int		(*restore)(int);	/* +0x40 */
};

struct sparcfb_shmem {
	unsigned int	magic;
	int		word4;
	struct sparcfb	fb[SPARCFB_MAX];
};

struct saved_rect {
	int			id;		/* +0 */
	int			index;		/* +4 */
	struct saved_rect	*next;		/* +8 */
	int			pixelBytes;	/* +0xc */
	struct sparcfb_rect	rect;		/* +0x10 */
	int			size;		/* +0x18 */
};						/* the pixels follow */

struct prom_reg {
	unsigned int	space;
	unsigned int	addr;
	unsigned int	size;
};

struct prom_range {
	unsigned int	child_space;
	unsigned int	child_addr;
	unsigned int	parent_space;
	unsigned int	parent_addr;
	unsigned int	size;
};

extern void	*kernel_pmap;
extern void	*kernel_map;
extern unsigned int page_size;

extern int	prom_stack_init();
extern int	prom_stack_fini();
extern int	prom_rootnode();
extern int	prom_findnode_byname();
extern int	prom_parentnode();
extern int	prom_getproplen();
extern int	prom_getprop();
extern unsigned int map_alloc();
extern int	pmap_enter_dev();
extern int	kmem_alloc_wired();
extern int	kmem_free();
extern int	blkclr();
extern int	printf();
extern int	panic();

int	find_node(char *name);
int	cg14ConfigDisplay(int index, int node);
int	cg6ConfigDisplay(int index, int node);
int	s24ConfigDisplay(int index, int node);

volatile struct sparcfb_shmem	*sparcfbs = 0;
struct sparcfb_shmem		fakeshmem;

int
sparcfbConfigDisplay(int index)
{
	int node;

	if (sparcfbs == 0) {
		sparcfbs = &fakeshmem;
		blkclr(sparcfbs, sizeof (struct sparcfb_shmem));
		sparcfbs->magic = SPARCFB_MAGIC;
	}
	node = find_node("cgfourteen");
	if (node && cg14ConfigDisplay(0, node) == 0)
		return 0;
	node = find_node("cgsix");
	if (node && cg6ConfigDisplay(0, node) == 0)
		return 0;
	node = find_node("SUNW,tcx");
	if (node && s24ConfigDisplay(0, node) == 0)
		return 0;
	return IO_R_NO_DEVICE;
}

int
find_node(char *name)
{
	char stack[340];
	int sp, node;

	sp = prom_stack_init(stack, sizeof (stack));
	node = prom_findnode_byname(prom_rootnode(), name, sp);
	if (node == 0)
		return 0;
	prom_stack_fini(sp);
	return node;
}

int
getproperty(int node, char *name, int value)
{
	int property;

	switch (prom_getproplen(node, name)) {
	case 0:
		return 1;
	case 4:
		prom_getprop(node, name, &property);
		return property;
	case -1:
	default:
		return value;
	}
}

int
cg14ConfigDisplay(int index, int node)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	unsigned int address[2];
	struct prom_reg reg[2];
	int len;

	/* the length is the truth value of the comparison, as in the original */
	if (len = prom_getproplen(node, "address") > 0) {
		if (len > 8)
			printf("buffer too small\n");
		prom_getprop(node, "address", address);
	}
	prom_getprop(node, "reg", reg);
	fb->type = SPARCFB_CG14;
	fb->word4 = 0;
	fb->width = getproperty(node, "width", 1152);
	fb->height = getproperty(node, "height", 900);
	fb->fb8 = (unsigned char *)address[1];
	fb->fb32 = (unsigned char *)address[1];
	fb->regs = (volatile unsigned int *)address[0];
	fb->size = fb->width * fb->height;
	fb->depth = 8;
	fb->pixelBytes = 1;
	fb->rowBytes = fb->width * fb->pixelBytes;
	return 0;
}

int
s24ConfigDisplay(int index, int node)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	struct prom_reg reg[40];
	struct prom_range ranges[20];
	unsigned int offset = 0;
	int parent, i, npages;
	unsigned int base, va, pa, regs;

	prom_getprop(node, "reg", reg);
	parent = prom_parentnode(node);
	if (parent) {
		if (prom_getproplen(parent, "ranges")) {
			prom_getprop(parent, "ranges", ranges);
			offset = ranges[reg[0].space].parent_addr;
		}
	} else
		panic("Can't get parent node\n");

	base = map_alloc(0x100000, page_size);
	va = base;
	pa = reg[0].addr + offset;
	npages = 0x100000 / page_size;
	for (i = 0; i < npages; i++) {
		pmap_enter_dev(kernel_pmap, va, pa, 0, 3, 0, 1);
		va += page_size;
		pa += page_size;
	}
	regs = map_alloc(0x2000, page_size);
	pa = reg[8].addr + offset;
	pmap_enter_dev(kernel_pmap, regs, pa, 0, 3, 0, 1);

	fb->type = SPARCFB_S24;
	fb->word4 = 0;
	fb->width = getproperty(node, "width", 1152);
	fb->height = getproperty(node, "height", 900);
	fb->fb8 = (unsigned char *)base;
	fb->fb32 = 0;
	fb->word8 = 0;
	fb->regs = (volatile unsigned int *)regs;
	fb->size = fb->width * fb->height;
	fb->depth = 8;
	fb->pixelBytes = 1;
	fb->rowBytes = fb->width * fb->pixelBytes;
	return 0;
}

int
cg6ConfigDisplay(int index, int node)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	struct prom_reg reg[1];
	unsigned int address[1];
	unsigned int regs;		/* never set, as in the original */
	int len;

	if (len = prom_getproplen(node, "address") > 0) {
		if (len > 4)
			printf("buffer too small\n");
		prom_getprop(node, "address", address);
	}
	prom_getprop(node, "reg", reg);
	fb->type = SPARCFB_CG6;
	fb->word4 = 0;
	fb->width = getproperty(node, "width", 1152);
	fb->height = getproperty(node, "height", 900);
	fb->fb8 = (unsigned char *)address[0];
	fb->fb32 = (unsigned char *)address[0];
	fb->regs = (volatile unsigned int *)regs;
	fb->size = fb->width * fb->height;
	fb->depth = 8;
	fb->pixelBytes = 1;
	fb->rowBytes = fb->width * fb->pixelBytes;
	return 0;
}

int
sparcfbLoadCmap(int index)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	switch (fb->type) {
	case SPARCFB_CG14: {
		unsigned int *clut = (unsigned int *)fb->regs + 0x1000;

		clut[0] = 0;
		clut[0x99] = 0x999999;
		clut[0x66] = 0x666666;
		clut[0xff] = 0xffffff;
		break;
	}
	case SPARCFB_CG6:
	case SPARCFB_S24: {
		volatile unsigned int *regs = fb->regs;

		regs[0] = 0;
		regs[1] = 0;
		regs[1] = 0;
		regs[1] = 0;
		regs[0] = 0xff000000;
		regs[1] = 0xff000000;
		regs[1] = 0xff000000;
		regs[1] = 0xff000000;
		regs[0] = 0x99000000;
		regs[1] = 0x99000000;
		regs[1] = 0x99000000;
		regs[1] = 0x99000000;
		regs[0] = 0x66000000;
		regs[1] = 0x66000000;
		regs[1] = 0x66000000;
		regs[1] = 0x66000000;
		regs[0] = 0;
		break;
	}
	default:
		return -1;
	}
	return 0;
}

int
sparcfbClearDisplay(int index, int color)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	unsigned int *p, *end, pixel;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	end = (unsigned int *)(fb->fb8 + fb->size);
	pixel = (color << 24) | color;
	for (p = (unsigned int *)fb->fb8; p < end; p++)
		*p = pixel;
	return 0;
}

int
sparcfbFillRect(int index, struct sparcfb_rect *r, int color)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	unsigned int x, y, width, height, i, j, pixel;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	x = r->x;
	y = r->y;
	width = r->width;
	height = r->height;
	switch (fb->pixelBytes) {
	case 1:
		for (i = 0; i < height; i++) {
			unsigned char *p = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;

			for (j = 0; j < width; j++)
				*p++ = color;
			y++;
		}
		break;
	case 4:
		pixel = (color << 24) | color;
		for (i = 0; i < height; i++) {
			unsigned int *p = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);

			for (j = 0; j < width; j++)
				*p++ = pixel;
			y++;
		}
		break;
	default:
		return IO_R_UNSUPPORTED;
	}
	return 0;
}

int
sparcfbMoveRect(int index, struct sparcfb_rect *r, int newx, int newy)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	unsigned int x, y, width, height, i, j;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	x = r->x;
	y = r->y;
	width = r->width;
	height = r->height;
	switch (fb->pixelBytes) {
	case 1:
		for (i = 0; i < height; i++) {
			unsigned char *from = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;
			unsigned char *to = fb->fb8 + newy * fb->rowBytes + newx * fb->pixelBytes;

			for (j = 0; j < width; j++)
				*to++ = *from++;
			y++;
			newy++;
		}
		break;
	case 4:
		for (i = 0; i < height; i++) {
			unsigned int *from = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);
			unsigned int *to = (unsigned int *)(fb->fb32 + newy * fb->rowBytes + newx * fb->pixelBytes);

			for (j = 0; j < width; j++)
				*to++ = *from++;
			y++;
			newy++;
		}
		break;
	default:
		return IO_R_UNSUPPORTED;
	}
	return 0;
}

int
sparcfbDrawRect(int index, struct sparcfb_rect *r, int depth, unsigned char *bits)
{
	int ret = IO_R_UNSUPPORTED;
	int height = r->height;
	int x = r->x;
	int y = r->y;
	int width = r->width;
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	int shift, data, j;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	switch (depth) {
	case 1: {
		int skip = fb->rowBytes / fb->pixelBytes - width;

		if (fb->depth == 24) {
			static const unsigned int color[2] = { 0xffffff, 0 };
			unsigned int *p = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);

			shift = 0;
			data = 0;
			while (--height >= 0) {
				for (j = width; --j >= 0; ) {
					if (--shift < 0) {
						data = *bits++;
						shift = 7;
					}
					*p++ = color[(data >> shift) & 1];
				}
				p += skip;
			}
		} else {
			static const unsigned char color[2] = { 0xff, 0 };
			unsigned char *p = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;

			shift = 0;
			data = 0;
			while (--height >= 0) {
				for (j = width; --j >= 0; ) {
					if (--shift < 0) {
						data = *bits++;
						shift = 7;
					}
					*p++ = color[(data >> shift) & 1];
				}
				p += skip;
			}
		}
		ret = 0;
		break;
	}
	case 2: {
		int skip = fb->rowBytes / fb->pixelBytes - width;

		if (fb->depth == 24) {
			static const unsigned int color[4] = { 0xffffff, 0x999999, 0x666666, 0 };
			unsigned int *p = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);

			shift = 0;
			data = 0;
			while (--height >= 0) {
				for (j = width; --j >= 0; ) {
					if ((shift -= 2) < 0) {
						data = *bits++;
						shift = 6;
					}
					*p++ = color[(data >> shift) & 3];
				}
				p += skip;
			}
		} else {
			static const unsigned char color[4] = { 0xff, 0x99, 0x66, 0 };
			unsigned char *p = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;

			shift = 0;
			data = 0;
			while (--height >= 0) {
				for (j = width; --j >= 0; ) {
					if ((shift -= 2) < 0) {
						data = *bits++;
						shift = 6;
					}
					*p++ = color[(data >> shift) & 3];
				}
				p += skip;
			}
		}
		ret = 0;
		break;
	}
	case 8:
	case 12:
	case 24:
		ret = IO_R_UNSUPPORTED;
		break;
	}
	return ret;
}

#define SAVED_BYTES	0xc04		/* also the whole size of the static record */
#define SAVED_MAX	10

static struct saved_rect	*usedRects = 0;
static struct saved_rect	*freeRects = 0;
static int			lastId = 0;
static int			freeCount = 0;
static int			staticBytes = SAVED_BYTES;
/* no room for the head of the record, as in the original */
static int			staticRect[SAVED_BYTES / sizeof (int)];

int
sparcfbSaveRect(int index, struct sparcfb_rect *r)
{
	int width = r->width;
	int height = r->height;
	int x = r->x;
	int y = r->y;
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	struct saved_rect *s, *prev;
	int bytes, skip;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	bytes = width * fb->pixelBytes * height + 4;
	prev = 0;
	for (s = freeRects; s; s = s->next) {
		if (s->size >= bytes)
			break;
		prev = s;
	}
	if (s) {
		freeCount--;
		if (prev)
			prev->next = s->next;
		else
			freeRects = s->next;
	} else if (bytes > staticBytes) {
		if (kmem_alloc_wired(kernel_map, &s, bytes + sizeof (struct saved_rect)))
			return -1;
	} else {
		s = (struct saved_rect *)staticRect;
		staticBytes = 0;
	}
	s->id = ++lastId;
	s->size = bytes;
	s->index = index;
	s->next = usedRects;
	usedRects = s;
	s->pixelBytes = fb->pixelBytes;
	s->rect.x = r->x;
	s->rect.y = r->y;
	s->rect.width = r->width;
	s->rect.height = r->height;
	skip = fb->rowBytes / fb->pixelBytes - width;
	switch (fb->pixelBytes) {
	case 1: {
		unsigned char *to = (unsigned char *)(s + 1);
		unsigned char *from = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;

		while (--height >= 0) {
			for (width = r->width; --width >= 0; )
				*to++ = *from++;
			from += skip;
		}
		break;
	}
	case 4: {
		unsigned int *to = (unsigned int *)(s + 1);
		unsigned int *from = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);

		while (--height >= 0) {
			for (width = r->width; --width >= 0; )
				*to++ = *from++;
			from += skip;
		}
		break;
	}
	}
	return s->id;
}

int
sparcfbRestoreRect(int index, int id)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	struct saved_rect *s, *prev;
	int width, height, x, y, skip;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	prev = 0;
	for (s = usedRects; s; s = s->next) {
		/* an assignment, as in the original: the first record with a number */
		if (id = s->id)
			break;
		prev = s;
	}
	if (s == 0 || s->pixelBytes != fb->pixelBytes)
		return IO_R_INVALID_ARG;
	width = s->rect.width;
	height = s->rect.height;
	x = s->rect.x;
	y = s->rect.y;
	skip = fb->rowBytes / fb->pixelBytes - width;
	switch (fb->pixelBytes) {
	case 1: {
		unsigned char *from = (unsigned char *)(s + 1);
		unsigned char *to = fb->fb8 + y * fb->rowBytes + x * fb->pixelBytes;

		while (--height >= 0) {
			for (width = s->rect.width; --width >= 0; )
				*to++ = *from++;
			to += skip;
		}
		break;
	}
	case 4: {
		unsigned int *from = (unsigned int *)(s + 1);
		unsigned int *to = (unsigned int *)(fb->fb32 + y * fb->rowBytes + x * fb->pixelBytes);

		while (--height >= 0) {
			for (width = s->rect.width; --width >= 0; )
				*to++ = *from++;
			to += skip;
		}
		break;
	}
	}
	if (prev)
		prev->next = s->next;
	else
		usedRects = s->next;
	if (freeCount >= SAVED_MAX) {
		if (s == (struct saved_rect *)staticRect)
			staticBytes = SAVED_BYTES;
		else
			kmem_free(kernel_map, s);	/* no size, as in the original */
	} else {
		s->next = freeRects;
		freeRects = s;
		freeCount++;
	}
	return 0;
}

int
sparcfbInvertRect(int index, struct sparcfb_rect *r)
{
	int x = (short)r->x;		/* the four are not used */
	int y = (short)r->y;
	int width = (short)r->width;
	int height = (short)r->height;
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	struct saved_rect *s;
	unsigned int *p;
	int id, n;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	id = sparcfbSaveRect(index, r);
	if (id < 0)
		return id;
	for (s = usedRects; s; s = s->next)
		if (id = s->id)
			break;
	p = (unsigned int *)(s + 1);
	n = s->size / sizeof (int);
	while (--n >= 0) {
		*p = ~*p;
		p++;
	}
	return sparcfbRestoreRect(index, id);
}

int
sparcfbRestoreMode(int index)
{
	volatile struct sparcfb *fb = &sparcfbs->fb[index];
	unsigned int *p;
	int i, n;

	if ((unsigned int)index >= SPARCFB_MAX || fb->type == 0)
		return IO_R_NO_DEVICE;
	switch (fb->type) {
	case SPARCFB_CG14:
		if (fb->restore)
			(*fb->restore)(index);
		if (fb->depth != 8) {
			fb->depth = 8;
			fb->pixelBytes = 1;
			fb->rowBytes = fb->width * fb->pixelBytes;
		}
		break;
	case SPARCFB_CG6:
		if (fb->restore)
			(*fb->restore)(index);
		break;
	case SPARCFB_S24:
		if (fb->word4) {
			p = fb->word8;
			n = 0x100000;
			for (i = 0; i < n; i++)
				*p++ = 0x66;
		}
		fb->depth = 8;
		fb->pixelBytes = 1;
		fb->rowBytes = fb->width * fb->pixelBytes;
		sparcfbLoadCmap(index);
		break;
	default:
		return -1;
	}
	return 0;
}

int
Sparc_Framebuffer_Map(void)
{
	return 0;
}
