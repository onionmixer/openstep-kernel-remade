/*
 * bsd/dev/i386/FBConsPriv.h - kernel-private header (plan 379, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/FBConsole.c, whose
 * object matches the original kernel bytes.  The text is nearly the same as
 * Darwin 0.1 kernel/bsd/dev/i386/FBConsPriv.h; kept as project-authored under
 * D030/D032, without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

/*
 * Standard font.
 */
#define	CHAR_W	8
#define	CHAR_H	12
extern char ohlfs12[96][CHAR_H];

/*
 * Pixel masks, defining valid memory bits within a pixel.
 */
#define	PIXEL_MASK_16		0x0000ffff
#define	PIXEL_MASK_32		0x00ffffff

/*
 * Sizes (in pixels) for text and alert windows
 */
#define TEXT_WIN_WIDTH		640
#define TEXT_WIN_HEIGHT		480

#define ALERT_WIN_WIDTH		320
#define ALERT_WIN_HEIGHT	200

/*
 * Misc. constants.
 */
#define	TAB_SIZE		8		// in characters

#endif	/* DRIVER_PRIVATE */
