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

/* 256 gray levels, never used (0xf00f9c60 in the original; the name is provisional) */
static const unsigned int grayLevels[256] = {
	0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000,
	0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000, 0x000000,
	0x000000, 0x010100, 0x020200, 0x030300, 0x040400, 0x050500, 0x060600, 0x070700,
	0x080800, 0x090900, 0x0a0a00, 0x0b0b00, 0x0c0c00, 0x0d0d00, 0x0e0e00, 0x0f0f00,
	0x101000, 0x111102, 0x121204, 0x131306, 0x141408, 0x15150a, 0x16160c, 0x17170e,
	0x181810, 0x191912, 0x1a1a14, 0x1b1b16, 0x1c1c18, 0x1d1d1a, 0x1e1e1c, 0x1f1f1e,
	0x202020, 0x212121, 0x222222, 0x232323, 0x242424, 0x252525, 0x262626, 0x272727,
	0x282828, 0x292929, 0x2a2a2a, 0x2b2b2b, 0x2c2c2c, 0x2d2d2d, 0x2e2e2e, 0x2f2f2f,
	0x303030, 0x313131, 0x323232, 0x333333, 0x343434, 0x353535, 0x363636, 0x373737,
	0x383838, 0x393939, 0x3a3a3a, 0x3b3b3b, 0x3c3c3c, 0x3d3d3d, 0x3e3e3e, 0x3f3f3f,
	0x404040, 0x414141, 0x424242, 0x434343, 0x444444, 0x454545, 0x464646, 0x474747,
	0x484848, 0x494949, 0x4a4a4a, 0x4b4b4b, 0x4c4c4c, 0x4d4d4d, 0x4e4e4e, 0x4f4f4f,
	0x505050, 0x515151, 0x525252, 0x535353, 0x545454, 0x555555, 0x565656, 0x575757,
	0x585858, 0x595959, 0x5a5a5a, 0x5b5b5b, 0x5c5c5c, 0x5d5d5d, 0x5e5e5e, 0x5f5f5f,
	0x606060, 0x616161, 0x626262, 0x636363, 0x646464, 0x656565, 0x666666, 0x676767,
	0x686868, 0x696969, 0x6a6a6a, 0x6b6b6b, 0x6c6c6c, 0x6d6d6d, 0x6e6e6e, 0x6f6f6f,
	0x707070, 0x717171, 0x727272, 0x737373, 0x747474, 0x757575, 0x767676, 0x777777,
	0x787878, 0x797979, 0x7a7a7a, 0x7b7b7b, 0x7c7c7c, 0x7d7d7d, 0x7e7e7e, 0x7f7f7f,
	0x808080, 0x818181, 0x828282, 0x838383, 0x848484, 0x858585, 0x868686, 0x878787,
	0x888888, 0x898989, 0x8a8a8a, 0x8b8b8b, 0x8c8c8c, 0x8d8d8d, 0x8e8e8e, 0x8f8f8f,
	0x909090, 0x919191, 0x929292, 0x939393, 0x949494, 0x959595, 0x969696, 0x979797,
	0x989898, 0x999999, 0x9a9a9a, 0x9b9b9b, 0x9c9c9c, 0x9d9d9d, 0x9e9e9e, 0x9f9f9f,
	0xa0a0a0, 0xa1a1a1, 0xa2a2a2, 0xa3a3a3, 0xa4a4a4, 0xa5a5a5, 0xa6a6a6, 0xa7a7a7,
	0xa8a8a8, 0xa9a9a9, 0xaaaaaa, 0xababab, 0xacacac, 0xadadad, 0xaeaeae, 0xafafaf,
	0xb0b0b0, 0xb1b1b1, 0xb2b2b2, 0xb3b3b3, 0xb4b4b4, 0xb5b5b5, 0xb6b6b6, 0xb7b7b7,
	0xb8b8b8, 0xb9b9b9, 0xbababa, 0xbbbbbb, 0xbcbcbc, 0xbdbdbd, 0xbebebe, 0xbfbfbf,
	0xc0c0c0, 0xc1c1c1, 0xc2c2c2, 0xc3c3c3, 0xc4c4c4, 0xc5c5c5, 0xc6c6c6, 0xc7c7c7,
	0xc8c8c8, 0xc9c9c9, 0xcacaca, 0xcbcbcb, 0xcccccc, 0xcdcdcd, 0xcecece, 0xcfcfcf,
	0xd0d0d0, 0xd1d1d1, 0xd2d2d2, 0xd3d3d3, 0xd4d4d4, 0xd5d5d5, 0xd6d6d6, 0xd7d7d7,
	0xd8d8d8, 0xd9d9d9, 0xdadada, 0xdbdbdb, 0xdcdcdc, 0xdddddd, 0xdedede, 0xdfdfdf,
	0xe0e0e0, 0xe1e1e1, 0xe2e2e2, 0xe3e3e3, 0xe4e4e4, 0xe5e5e5, 0xe6e6e6, 0xe7e7e7,
	0xe8e8e8, 0xe9e9e9, 0xeaeaea, 0xebebeb, 0xececec, 0xededed, 0xeeeeee, 0xefefef,
};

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
