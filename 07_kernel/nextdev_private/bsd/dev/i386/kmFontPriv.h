/*
 * bsd/dev/i386/kmFontPriv.h - kernel-private header (plan 336, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/kmGraphics.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/kmFontPriv.h; kept as project-authored under D030/D032,
 * without Darwin's notices (license judgement: D017).
 */

#ifdef KERNEL_PRIVATE

typedef struct {
	short width;
	short height;
	short xoff;
	short yoff;
} bbox_t;

typedef struct {
	bbox_t bbx;
	short dwidth;
	int bitx;
} bitmap_t;

#define	FONTNAMELEN		128
#define	ENCODEBASE		0x20
#define	ENCODELAST		0x7F

typedef struct {
	char font[FONTNAMELEN+1];
	unsigned short size;
	bbox_t bbx;
	bitmap_t bitmaps[ENCODELAST - ENCODEBASE + 1];
	const unsigned char bits[0];
} font_t;

/*
 * For 'c' output.
 */
typedef struct {
	char *font;
	unsigned short size;
	bbox_t bbx;
	bitmap_t bitmaps[ENCODELAST - ENCODEBASE + 1];
	const unsigned char *bits;
} font_c_t;

#endif /* KERNEL_PRIVATE */
