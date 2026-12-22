/*
 * bsd/dev/sparc/kmGraphics.m (plan 1067).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * 0xf00bd880-0xf00bdce4).  The text is that of bsd/dev/i386/kmGraphics.m of
 * this repository (nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/kmGraphics.m) with the changes the bytes require; kept
 * as project-authored under D027/D030, without Darwin's notices (license
 * judgement: D017).
 */

#import <mach/boolean.h>
#import <bsd/dev/kmreg_com.h>
#import <bsd/dev/i386/kmFontPriv.h>
#import <bsd/dev/i386/kmDevice.h>

#import <bsd/dev/i386/NSPanel.h>
#import <bsd/dev/i386/TimesItalic14.h>

#define BACKGROUND_BYTE (KM_COLOR_LTGRAY | \
                   (KM_COLOR_LTGRAY << 2) | \
                   (KM_COLOR_LTGRAY << 4) | \
                   (KM_COLOR_LTGRAY << 6))

#define TEXT_COLOR		KM_COLOR_BLACK	/* plan 336: 4.2 color */

#define	BITSPIXEL		2
#define PIXELS_PER_BYTE		(8/BITSPIXEL)

#define SCREEN_W	1120
#define SCREEN_H	832
#define PANEL_DX	6		/* provisional: the panel is at 410, not 404 */

static char 
    kmTextBitmap[(NS_PANEL_TEXT_W * NS_PANEL_TEXT_H * BITSPIXEL + 7) / 8];
static char *fb = kmTextBitmap;
static font_c_t *fontp = &Times_Italic_14;
static int panel_width, panel_height;	/* plan 336: set by drawGraphicPanel: */
static int text_width, text_height;
static int panel_xorg, panel_yorg;

#define XMARGIN		0
#define YMARGIN		2		// empirically derived!

/*
 * The current position
 */
static int xpos;
static int ypos;

static void blit_bm(bitmap_t *bmp);
static void image_bitmap(IOConsoleInfo *console);

#if notdef
static char *bm_malloc(int size, int clear)
{
    return (char *)kalloc(size);
}
#endif

static inline bitmap_t *
getbm(unsigned char c)
{
	return &fontp->bitmaps[c - ENCODEBASE];
}

static void eraserect()
{
    int i;
    for (i = 0; i < sizeof(kmTextBitmap); i++) {
        kmTextBitmap[i] = BACKGROUND_BYTE;
    }
}



static inline int
bmbit(bitmap_t *bmp, int x, int y)
{
	int bitoffset;
	
	bitoffset = bmp->bitx + y * bmp->bbx.width + x;
	return (fontp->bits[bitoffset >> 3] >> (7 - (bitoffset & 0x7))) & 1;
}

static unsigned char *lastfbaddr;
static unsigned char fbbyte;

/*
 * Set a bit in the 'frame buffer'.  Assumes that left-most displayed pixel
 * is most significant in the frame buffer byte.  Also that 0,0 is at lowest
 * address of frame buffer.
 */
static inline void
setfbbit(int x, int y, int color)
{
	unsigned char *fbaddr;
	int bitoffset;
	int mask;
	int bitshift;
	
	bitoffset = ((y * text_width) + x) * BITSPIXEL;
	fbaddr = fb + (bitoffset >> 3);
	if (fbaddr != lastfbaddr) {
		if (lastfbaddr)
			*lastfbaddr = fbbyte;
		fbbyte = *fbaddr;
		lastfbaddr = fbaddr;
	}
	bitshift = (8 - BITSPIXEL) - (bitoffset & 0x7);
	color <<= bitshift;
	mask = ~(-1 << BITSPIXEL) << bitshift;
	fbbyte = (fbbyte & ~mask) | (color & mask);
}

static inline void
flushbits(void)
{
	if (lastfbaddr)
		*lastfbaddr = fbbyte;
	lastfbaddr = 0;
}

/*
 * Assumes bitmap is in PS format, ie. origin is lower left corner.
 */
static void
blit_bm(bitmap_t *bmp)
{
	int x, y;
	/*
	 * x and y are in fb coordinate system
	 * xoff and yoff are in ps coordinate system
	 */
	for (y = 0; y < bmp->bbx.height; y++)
	{
		for (x = 0; x < bmp->bbx.width; x++)
		{
			int theBit = bmbit(bmp, x, (bmp->bbx.height - y - 1));
			if (theBit) setfbbit(xpos + bmp->bbx.xoff + x, 
					ypos - bmp->bbx.yoff - y,
					TEXT_COLOR);
		}
	}
	flushbits();
	xpos += bmp->dwidth;
}

static void
image_bitmap(IOConsoleInfo *console)
{
	struct km_drawrect rect;
	
	rect.width = text_width;
	rect.height = text_height;
	rect.x = panel_xorg + NS_PANEL_TEXT_X;
	rect.y = panel_yorg + NS_PANEL_TEXT_Y;
	rect.data.bits = (void *)fb;
	
	(void)(*console->DrawRect)(console, &rect);
}

@implementation kmDevice (KmGraphics)

- (void)graphicPanelString:(char *)str
{
	int lines;
	char lastchar;
	bitmap_t *bmp;
	int deflead;
	const unsigned char *string;
	
	if (fbMode != SCM_GRAPHIC)
	    return;
	
	lastfbaddr = 0;
	text_width = NS_PANEL_TEXT_W;
	text_height = NS_PANEL_TEXT_H;
	eraserect();
	
	for(lines = 0, string = str, lastchar = '\0'; *string; string++) {
	    lastchar = *string;
	    if (lastchar == '\n')
		lines++;
	}
	if (lastchar != '\n')
	    lines++;
	
	/* Round up origin points. */
	panel_xorg = (panel_xorg + PIXELS_PER_BYTE - 1) &
		     ~(PIXELS_PER_BYTE - 1);
	/* Round down width and height */
	text_width &= ~(PIXELS_PER_BYTE - 1);
	
	deflead = fontp->bbx.height + (fontp->bbx.height + 9) / 10;

	/* plan 336: the 4.2 panel centres the lines vertically */
	ypos = YMARGIN + (text_height - deflead * (lines - 1)) / 2;

	for (string = str; *string; ) {
	    const char *line;
	    int len;
	    
	    /* Center this line */
	    for (line = string, len = 0; *line && (*line != '\n'); line++) {
		bmp = getbm(*line);
		len += bmp->dwidth;
	    }
	    xpos = XMARGIN + (text_width - len) / 2;

	    for (; *string; string++) {
		if (*string == '\n') {
		    string++;
		    break;
		}
		bmp = getbm(*string);
		blit_bm(bmp);
	    }
	    ypos += deflead;
	}
	(void) image_bitmap(fbp[FB_DEV_NORMAL]);
}

- (void)drawGraphicPanel:(GraphicPanelType) panelType
{
	struct km_drawrect rect;
	
	if (fbMode != SCM_GRAPHIC)
	    return;
	/* plan 336: the panel size is also kept in panel_width/height */
	rect.width = panel_width = NS_PANEL_WIDTH;
	rect.height = panel_height = NS_PANEL_HEIGHT;
	rect.x = panel_xorg = (SCREEN_W - rect.width) / 2 + PANEL_DX;
        rect.y = panel_yorg = (SCREEN_H - rect.height) / 2 + NS_PANEL_DY;
	rect.data.bits = (void *)(NSPanel);
	(void) (*fbp[FB_DEV_NORMAL]->DrawRect)(fbp[FB_DEV_NORMAL], &rect);
}

@end
