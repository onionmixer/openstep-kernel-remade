/*
 * FBConsole.c -- the console on the SPARC frame buffers (OPENSTEP 4.2 SPARC
 * kernel): text [0xf00bdef0, 0xf00befbc), __data [0xf0120550, 0xf0120a48).
 *
 * Authored for this project (D024; plans 1043 and 1044; D381, D382):
 * written from the original SPARC bytes; the order and the structure of the
 * functions follow the x86 file of this project.  The text is nearly the
 * same as Darwin 0.1 bsd/dev/i386/FBConsole.c.  Main differences: all
 * drawing goes through the sparcfb functions, one color table serves every
 * depth, and DrawRect and EraseRect draw.
 * Kept as project-authored under D027/D030, without Darwin's notices
 * (license judgement: D017).
 *
 * Kept as the original has it: InitWindow() draws the inner line at the top
 * of the border in the foreground color.  Eight bytes of its frame are not
 * used; what they were is not known.
 *
 * The sparcfb functions and sparcfbs are in code that is not reconstructed
 * yet; their types here are read from the calls.  The names of the
 * structures, fields, macros and static functions are provisional.
 */

#import <mach/boolean.h>
#import <sys/types.h>
#import <bsd/dev/i386/ConsoleSupport.h>
#import <bsd/dev/i386/FBConsPriv.h>
#import <bsd/dev/i386/ohlfs12.h>
#import <architecture/ascii_codes.h>

#define	NIL	(0)

extern void	*IOMalloc(int);
extern void	IOFree(void *, int);
extern int	IOLog(const char *, ...);
static int	unused_static[15];	/* 60 bytes of __bss that nothing refers to; the original owner is not known */

/* Window margins */
#define BG_MARGIN	2	/* pixels of background to leave as margin */
#define FG_MARGIN	1	/* pixels of foreground to leave as margin */
#define TOTAL_MARGIN	(BG_MARGIN + FG_MARGIN)

/* What an alert panel saves around its window */
#define SAVE_MARGIN	10
#define SAVE_HEIGHT	24

/* Colors */
#define COLOR_WHITE	0x00ffffff
#define COLOR_LTGRAY	0x00999999
#define COLOR_DKGRAY	0x00666666
#define COLOR_BLACK	0x00000000

/* The screen that the DrawRect and EraseRect coordinates refer to */
#define VIDEO_W		1132
#define VIDEO_H		832

/*
 * The frame buffer driver.  The first argument is the number of the screen.
 */
struct sparcfb_rect {
	unsigned short	x;
	unsigned short	y;
	unsigned short	width;
	unsigned short	height;
};

struct sparcfb {
	int		pad0[10];
	unsigned int	width;			/* +40 */
	unsigned int	height;			/* +44 */
	int		pad48[5];
};					/* 68 bytes */

extern struct sparcfb *sparcfbs;

extern int	sparcfbFillRect(int, struct sparcfb_rect *, int);
extern int	sparcfbInvertRect(int, struct sparcfb_rect *);
extern int	sparcfbDrawRect(int, struct sparcfb_rect *, int, void *);
extern int	sparcfbMoveRect(int, struct sparcfb_rect *, int, int);
extern void	*sparcfbSaveRect(int, struct sparcfb_rect *);
extern int	sparcfbRestoreRect(int, void *);
extern int	sparcfbClearDisplay(int, int);
extern int	sparcfbRestoreMode(int);

/*
 * Ansi sequence state.
 */
typedef enum {
	AS_NORMAL,
	AS_ESCAPE,
	AS_BRACKET,
	AS_R
} ansi_state_t;

#define ANSI_STACK_SIZE	3

typedef struct _t_Console {
	unsigned int	width;			/* of the screen, in pixels */
	unsigned int	height;
	ScreenMode	window_type;

	/*
	 * The window (SCM_TEXT or SCM_ALERT): origin in pixels, size in
	 * characters and in pixels, cursor in characters.
	 */
	int		window_origin_x;
	int		window_origin_y;
	int		chars_per_row;
	int		pixels_per_row;
	int		chars_per_column;
	int		pixels_per_column;
	int		curr_row;
	int		curr_column;

	unsigned int	baseground;
	unsigned int	background;
	unsigned int	foreground;
	unsigned int	dark_grey;
	unsigned int	light_grey;
	boolean_t	has_title;

	ansi_state_t	ansi_state;
	u_char		ansi_stack[ANSI_STACK_SIZE];
	u_char		*ansi_stack_p;

	void		*saved;			/* what is under an alert panel */
} ConsoleRep, *ConsolePtr;

static void Fill(int x, int y, int width, int height, unsigned pixel)
/* Fill a rectangle of the screen. */
{
	struct sparcfb_rect r;

	r.x = x;
	r.y = y;
	r.width = width;
	r.height = height;
	sparcfbFillRect(0, &r, pixel);
}

static void FlipCursor(ConsolePtr console)
/* Turn the cursor on or off: invert the current character. */
{
	struct sparcfb_rect r;

	r.y = console->window_origin_y + console->curr_row * CHAR_H;
	r.x = console->window_origin_x + console->curr_column * CHAR_W;
	r.width = CHAR_W;
	r.height = CHAR_H;
	sparcfbInvertRect(0, &r);
}

static void SwapForegroundAndBackground(ConsolePtr console)
{
	int temp_color;

	temp_color = console->foreground;
	console->foreground = console->background;
	console->background = temp_color;
}

static void Rect(
	ConsolePtr console,
	int origin_x, int origin_y,
	int width, int height,
	unsigned pixel)
{
	Fill(origin_x, origin_y, width, height, pixel);
}

static void HorizLine(
	ConsolePtr console,
	int origin_x, int origin_y, int length,
	unsigned pixel)
{
	Fill(origin_x, origin_y, length, 1, pixel);
}

static void VertLine(
	ConsolePtr console,
	int origin_x, int origin_y, int length,
	unsigned pixel)
{
	Fill(origin_x, origin_y, 1, length, pixel);
}

static void ClearWindow(ConsolePtr console)
/* Set the whole window to background.  The cursor is off. */
{
	Fill(console->window_origin_x, console->window_origin_y,
	    console->pixels_per_row, console->pixels_per_column,
	    console->background);
}

static void WipeScreen(ConsolePtr console, const unsigned pixel)
/* Fill the screen. */
{
	sparcfbClearDisplay(0, pixel);
}

static void ClearToEOL(ConsolePtr console)
/* Clear from the cursor to the end of the line.  The cursor is off. */
{
	Fill(console->window_origin_x + console->curr_column * CHAR_W,
	    console->window_origin_y + console->curr_row * CHAR_H,
	    console->pixels_per_row - console->curr_column * CHAR_W, CHAR_H,
	    console->background);
}

static void Erase(ConsolePtr console)
/* Erase the current character. */
{
	int start_y = console->window_origin_y + console->curr_row * CHAR_H;
	int start_x = console->window_origin_x + console->curr_column * CHAR_W;

	Fill(start_x, start_y,
	    CHAR_W, CHAR_H, console->background);
}

#define ENCODEBASE ' '

static void BltChar(ConsolePtr console, const char c)
/* Paint one character at (curr_column, curr_row). */
{
	struct sparcfb_rect r;
	char *glyphbase;

	Erase(console);

	/* Skip non-printing characters. */
	if (c < ENCODEBASE)
		return;

	glyphbase = ohlfs12[c - ENCODEBASE];
	r.x = console->window_origin_x + console->curr_column * CHAR_W;
	r.y = console->window_origin_y + console->curr_row * CHAR_H;
	r.width = CHAR_W;
	r.height = CHAR_H;
	sparcfbDrawRect(0, &r, 1, glyphbase);
	console->curr_column++;
}

static void FBPutC(ConsolePtr console, char c)
/* Write one character to the screen.  The cursor is on before and after. */
{
	struct sparcfb_rect r;
	int	repeat;
	int	i;

	switch (console->ansi_state) {
	case AS_NORMAL:
		if (c == esc) {
			console->ansi_state = AS_ESCAPE;
			return;
		} else
			break;

	case AS_ESCAPE:
		switch (c) {
		case '[':
			console->ansi_state = AS_BRACKET;
			return;
		default:
			console->ansi_state = AS_NORMAL;
			break;			/* falls into AS_BRACKET */
		}

	case AS_BRACKET:
		if (c >= '0' && c <= '9') {
			*console->ansi_stack_p =
			    *console->ansi_stack_p * 10 + (c - '0');
			return;
		} else if (c == ';') {
			if (console->ansi_stack_p <
			    &console->ansi_stack[ANSI_STACK_SIZE])
				console->ansi_stack_p++;
			return;
		}
		for (i = 0; i < ANSI_STACK_SIZE; i++) {
			if (console->ansi_stack[i] == 0)
				console->ansi_stack[i] = 1;
		}
		repeat = *console->ansi_stack_p;
		FlipCursor(console);		/* cursor off */
		switch (c) {
		case 'A':
			while (repeat--) {
				if (console->curr_row)
					console->curr_row--;
			}
			break;

		case 'B':
			while (repeat--)
				console->curr_row++;
			break;

		case 'C':
			while (repeat--)
				console->curr_column++;
			break;

		case 'D':
			while (repeat--) {
				if (console->curr_column)
					console->curr_column--;
			}
			break;

		case 'E':
			console->curr_column = 0;
			while (repeat--)
				console->curr_row++;
			break;

		case 'H':
		case 'f':
			console->curr_column = *console->ansi_stack_p - 1;
			console->ansi_stack_p--;
			console->curr_row = *console->ansi_stack_p - 1;
			console->ansi_stack_p--;
			break;

		case 'K':
			ClearToEOL(console);
			break;

		case 'm':
			console->ansi_stack_p -= 2;
			break;
		}
		console->ansi_stack_p = &console->ansi_stack[1];
		for (i = 0; i < ANSI_STACK_SIZE; i++)
			console->ansi_stack[i] = 0;
		console->ansi_state = AS_NORMAL;
		goto proceed;
	}

	FlipCursor(console);			/* cursor off */
	switch (c) {
	case '\r':
		console->curr_column = 0;
		break;

	case '\n':
		console->curr_column = 0;
		console->curr_row++;
		break;

	case '\b':
		if (console->curr_column == 0)
			break;
		console->curr_column--;
		break;

	case '\t':
		/* Erase up to and including the next tab stop. */
	    {
		int col, num_cols;

		num_cols = TAB_SIZE - (console->curr_column % TAB_SIZE);
		FlipCursor(console);		/* cursor on */
		for (col = 0; col < num_cols; col++)
			FBPutC(console, ' ');
		FlipCursor(console);		/* cursor off */
		break;
	    }

	case np:
		console->curr_row = console->curr_column = 0;
		ClearWindow(console);
		break;

	case eot:
		console->curr_column++;
		break;

	default:
		BltChar(console, c);
		break;
	}

	/* The cursor is off. */
proceed:
	if (console->curr_column >= console->chars_per_row) {
		console->curr_column = 0;
		console->curr_row++;
	}

	if (console->curr_row >= console->chars_per_column) {
		/* Scroll by one row. */
		r.x = console->window_origin_x;
		r.y = console->window_origin_y + CHAR_H;
		r.width = console->pixels_per_row;
		r.height = console->pixels_per_column - CHAR_H;
		sparcfbMoveRect(0, &r, console->window_origin_x,
		    console->window_origin_y);
		console->curr_column = 0;
		console->curr_row--;
		ClearToEOL(console);
	}

	FlipCursor(console);			/* cursor on */
}

static void SetTitle(ConsolePtr console, const char *title)
/*
 * Draw the title bar and write the title into it; the bar takes two rows of
 * the window.  The cursor is on before and after.
 */
{
	struct sparcfb_rect r;
	int saved_curr_row = console->curr_row;
	int saved_curr_column = console->curr_column;
	int title_row, title_column;
	int title_len = strlen(title);
	int saved_origin_y;
	int pixel_num;

	if ((title_len == 0) || (title_len > console->chars_per_row)) {
		IOLog("console: Illegal title length (%d)\n", title_len);
		return;
	}
	FlipCursor(console);			/* old cursor off */
	if (console->has_title) {
		/* Take the old title bar back into the window. */
		console->window_origin_y -= CHAR_H * 2;
		console->chars_per_column += 2;
		console->pixels_per_column += CHAR_H * 2;
		saved_curr_row += 2;
	}

	/* Clear the bar, center the new title in it. */
	console->curr_row = 0;
	Rect(console,
	    console->window_origin_x,
	    console->window_origin_y,
	    CHAR_W * console->chars_per_row,
	    CHAR_H * 2 - BG_MARGIN,
	    console->foreground);
	saved_origin_y = console->window_origin_y;
	console->window_origin_y += CHAR_H / 2;
	console->curr_column = (console->chars_per_row - title_len) / 2;
	title_row = console->curr_row;
	title_column = console->curr_column;
	FlipCursor(console);			/* new cursor on */
	while (*title)
		FBPutC(console, *title++);
	FlipCursor(console);			/* new cursor off */
	r.y = console->window_origin_y + title_row * CHAR_H;
	r.x = console->window_origin_x + title_column * CHAR_W;
	r.width = title_len * CHAR_W;
	r.height = CHAR_H;
	sparcfbInvertRect(0, &r);
	console->window_origin_y = saved_origin_y;

	/* Grey lines one pixel away from the border of the title bar. */
	Rect(console,				/* inside top */
	    console->window_origin_x - BG_MARGIN,
	    console->window_origin_y - BG_MARGIN,
	    console->pixels_per_row + (BG_MARGIN * 2),
	    BG_MARGIN,
	    console->light_grey);
	Rect(console,				/* inside bottom */
	    console->window_origin_x - BG_MARGIN,
	    console->window_origin_y + CHAR_H * 2 - TOTAL_MARGIN - BG_MARGIN,
	    console->pixels_per_row + BG_MARGIN * 2,
	    BG_MARGIN,
	    console->dark_grey);
	for (pixel_num = 0; pixel_num < BG_MARGIN; pixel_num++) {
		Rect(console,			/* left */
		    console->window_origin_x - BG_MARGIN + pixel_num,
		    console->window_origin_y - BG_MARGIN + pixel_num,
		    1,
		    CHAR_H * 2 - 1 - (pixel_num * 2),
		    console->light_grey);
	}
	for (pixel_num = 1; pixel_num <= BG_MARGIN; pixel_num++) {
		Rect(console,			/* right */
		    console->window_origin_x + console->pixels_per_row +
			pixel_num - 1,
		    console->window_origin_y - pixel_num,
		    1,
		    CHAR_H * 2 - 1 - (BG_MARGIN - pixel_num) * 2,
		    console->dark_grey);
	}
	Rect(console,				/* outside bottom */
	    console->window_origin_x - TOTAL_MARGIN,
	    console->window_origin_y + CHAR_H * 2 - FG_MARGIN - BG_MARGIN,
	    console->pixels_per_row + TOTAL_MARGIN * 2,
	    FG_MARGIN,
	    console->foreground);

	/* The window loses two rows. */
	console->window_origin_y += CHAR_H * 2;
	console->chars_per_column -= 2;
	console->pixels_per_column -= CHAR_H * 2;

	/* Restore the old cursor; the y axis just changed. */
	console->curr_column = saved_curr_column;
	if (saved_curr_row > 0)
		console->curr_row = saved_curr_row - 2;
	else
		ClearToEOL(console);		/* new row 0 */
	FlipCursor(console);			/* old cursor on */
	console->has_title = TRUE;
}

static void UpdateWindowChars(ConsolePtr console)
/* Calculate the window size in characters. */
{
	console->chars_per_row = console->pixels_per_row / CHAR_W;
	console->chars_per_column = console->pixels_per_column / CHAR_H;
}

static void InitWindow(ConsolePtr console,
	int		width,
	int 		height,
	const char 	*title,
	boolean_t 	initWindow,
	boolean_t	saveUnder)
/*
 * Set the window parameters.  If initWindow is TRUE an empty window is drawn,
 * else a window is there already.
 */
{
	struct sparcfb_rect unused;	/* 8 bytes of the frame that nothing uses */

	/* Truncate the size to whole characters. */
	width  /= CHAR_W;
	height /= CHAR_H;
	width  *= CHAR_W;
	height *= CHAR_H;

	/* Ensure there's enough room for a border. */
	if (width > (console->width - TOTAL_MARGIN * 2))
		width = console->width - TOTAL_MARGIN * 2;
	if (height > (console->height - TOTAL_MARGIN * 2))
		height = console->height - TOTAL_MARGIN * 2;

	/* Center the window; its rows start at a multiple of 8 pixels. */
	console->window_origin_x   = (console->width - width) / 2;
	console->window_origin_y   = (console->height - height) / 2;
	console->pixels_per_row    = width;
	console->pixels_per_column = height;
	(unsigned)console->window_origin_x &= ~0x07;

	UpdateWindowChars(console);

	console->curr_column = 0;
	console->has_title = FALSE;

	if (initWindow) {
		if (saveUnder) {
			struct sparcfb_rect r;

			r.x = console->window_origin_x - SAVE_MARGIN;
			r.y = console->window_origin_y - SAVE_MARGIN;
			r.width = width + SAVE_MARGIN * 2;
			r.height = height + SAVE_HEIGHT;
			console->saved = sparcfbSaveRect(0, &r);
		}

		/* New window - cursor at origin. */
		console->curr_row = 0;
		console->has_title = FALSE;

		/* The border goes outside of the window. */
		Rect(console,				/* outside top */
		    console->window_origin_x - TOTAL_MARGIN,
		    console->window_origin_y - TOTAL_MARGIN,
		    width + TOTAL_MARGIN * 2,
		    FG_MARGIN,
		    console->foreground);
		Rect(console,				/* inside top */
		    console->window_origin_x - BG_MARGIN,
		    console->window_origin_y - BG_MARGIN,
		    width + BG_MARGIN * 2,
		    BG_MARGIN,
		    console->foreground);
		Rect(console,				/* inside bottom */
		    console->window_origin_x - BG_MARGIN,
		    console->window_origin_y + height,
		    width + BG_MARGIN * 2,
		    BG_MARGIN,
		    console->background);
		Rect(console,				/* outside bottom */
		    console->window_origin_x - TOTAL_MARGIN,
		    console->window_origin_y + height + BG_MARGIN,
		    width + TOTAL_MARGIN * 2,
		    FG_MARGIN,
		    console->foreground);
		Rect(console,				/* outside left */
		    console->window_origin_x - TOTAL_MARGIN,
		    console->window_origin_y - TOTAL_MARGIN,
		    FG_MARGIN,
		    height + TOTAL_MARGIN * 2,
		    console->foreground);
		Rect(console,				/* inside left */
		    console->window_origin_x - BG_MARGIN,
		    console->window_origin_y - BG_MARGIN,
		    BG_MARGIN,
		    height + BG_MARGIN * 2,
		    console->background);
		Rect(console,				/* inside right */
		    console->window_origin_x + width,
		    console->window_origin_y - BG_MARGIN,
		    BG_MARGIN,
		    height + BG_MARGIN * 2,
		    console->background);
		Rect(console,				/* outside right */
		    console->window_origin_x + width + BG_MARGIN,
		    console->window_origin_y - TOTAL_MARGIN,
		    FG_MARGIN,
		    height + TOTAL_MARGIN * 2,
		    console->foreground);

		/* Clear the window and draw a cursor. */
		ClearWindow(console);
		FlipCursor(console);			/* cursor on */
		SetTitle(console, title);
	} else {
		/*
		 * Leave the window, just update the title; a newline makes
		 * room at the lower left corner.
		 */
		console->curr_row = console->chars_per_column - 1;
		SetTitle(console, title);
		FBPutC(console, '\n');
	}
}

/*
 * The IOConsoleInfo functions.
 */
static void Free(IOConsoleInfo *cso)
{
	IOFree(cso->priv, sizeof(ConsoleRep));
	IOFree(cso, sizeof(IOConsoleInfo));
}

static void Init(
	IOConsoleInfo *cso,
	ScreenMode mode,
	boolean_t initScreenOrSaveUnder,
	boolean_t initWindow,
	const char *title)
{
	ConsolePtr console = (ConsolePtr)cso->priv;
	struct sparcfb *fb = sparcfbs;
	int i;

	console->baseground = COLOR_DKGRAY;
	console->background = COLOR_WHITE;
	console->foreground = COLOR_BLACK;
	console->dark_grey  = COLOR_DKGRAY;
	console->light_grey = COLOR_LTGRAY;
	console->width = fb->width;
	console->height = fb->height;

	console->ansi_state = AS_NORMAL;
	for (i = 0; i < ANSI_STACK_SIZE; i++)
		console->ansi_stack[i] = 0;
	console->ansi_stack_p = &console->ansi_stack[1];

	/* Initialize the screen, if appropriate. */
	if (initScreenOrSaveUnder && (console->window_type != SCM_ALERT)) {
		sparcfbRestoreMode(0);
		WipeScreen(console, console->baseground);
	}

	console->window_type = mode;
	switch (mode) {
	case SCM_TEXT:
		sparcfbRestoreMode(0);
		InitWindow(console, TEXT_WIN_WIDTH, TEXT_WIN_HEIGHT,
		    title, initWindow, 0 /* Don't save under */);
		break;
	case SCM_GRAPHIC:
		break;
	case SCM_ALERT:
		InitWindow(console, ALERT_WIN_WIDTH, ALERT_WIN_HEIGHT,
		    title, initWindow, 1 /* Save under */);
		break;
	default:
		panic("FBConsole/FBInitConsole: can't init");
	}
}

static int Restore(IOConsoleInfo *cso)
/* Put back what was under the alert panel. */
{
	ConsolePtr console = (ConsolePtr)cso->priv;

	if (console->window_type != SCM_ALERT) {
		IOLog("frameBuffer: bogus restore, mode %d\n",
		    console->window_type);
		return (-1);
	}
	return (sparcfbRestoreRect(0, console->saved));
}

static int DrawRect(IOConsoleInfo *cso, const struct km_drawrect *km_rect)
/* Draw a picture of 2 bits per pixel. */
{
	ConsolePtr console = (ConsolePtr)cso->priv;
	struct sparcfb_rect r;

	r.x = km_rect->x;
	r.y = km_rect->y;
	r.width = km_rect->width;
	r.height = km_rect->height;

	/* Correct the x and y values for the screen size. */
	r.x += (console->width - VIDEO_W) / 2;
	r.y += (console->height - VIDEO_H) / 2;

	r.x &= ~3;				/* down to 4 pixels */
	r.width = (r.width + 3) & ~3;		/* up to 4 pixels */

	return (sparcfbDrawRect(0, &r, 2, km_rect->data.bits));
}

static int EraseRect(IOConsoleInfo *cso, const struct km_drawrect *km_rect)
/* Fill a rectangle with one of the four colors. */
{
	ConsolePtr console = (ConsolePtr)cso->priv;
	struct sparcfb_rect r;
	int color;

	r.x = km_rect->x;
	r.y = km_rect->y;
	r.width = km_rect->width;
	r.height = km_rect->height;

	/* Correct the x and y values for the screen size. */
	r.x += (console->width - VIDEO_W) / 2;
	r.y += (console->height - VIDEO_H) / 2;

	r.x &= ~3;				/* down to 4 pixels */
	r.width = (r.width + 3) & ~3;		/* up to 4 pixels */

	switch (km_rect->data.fill) {
	case KM_COLOR_WHITE:
		color = COLOR_WHITE;
		break;
	case KM_COLOR_LTGRAY:
		color = COLOR_LTGRAY;
		break;
	case KM_COLOR_DKGRAY:
		color = COLOR_DKGRAY;
		break;
	default:
		color = COLOR_BLACK;
		break;
	}
	sparcfbFillRect(0, &r, color);
	return (0);
}

static void PutC(IOConsoleInfo *cso, char c)
/* Write one character to the screen. */
{
	FBPutC((ConsolePtr)cso->priv, c);
}

static void GetSize(IOConsoleInfo *cso, struct ConsoleSize *s)
/* Return the size of the window and of the screen. */
{
	ConsolePtr console = (ConsolePtr)cso->priv;

	s->cols = console->chars_per_row;
	s->rows = console->chars_per_column;
	s->pixel_width = console->width;
	s->pixel_height = console->height;
}

IOConsoleInfo *FBAllocateConsole(void)
{
	IOConsoleInfo *cso = (IOConsoleInfo *)IOMalloc(sizeof(IOConsoleInfo));

	if (cso == NIL)
		return NIL;
	cso->priv = (void *)IOMalloc(sizeof(ConsoleRep));
	if (cso->priv == NIL) {
		IOFree(cso, sizeof(IOConsoleInfo));
		return NIL;
	}
	cso->Free = Free;
	cso->Init = Init;
	cso->Restore = Restore;
	cso->DrawRect = DrawRect;
	cso->EraseRect = EraseRect;
	cso->PutC = PutC;
	cso->GetSize = GetSize;
	((ConsolePtr)cso->priv)->window_type = SCM_UNINIT;
	return cso;
}
