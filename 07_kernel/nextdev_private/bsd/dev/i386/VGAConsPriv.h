/*
 * bsd/dev/i386/VGAConsPriv.h - kernel-private header (plan 338, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/VGAConsole.c, whose
 * object matches the original kernel bytes.  The text is nearly the same as
 * Darwin 0.1 kernel/bsd/dev/i386/VGAConsPriv.h; kept as project-authored under
 * D030/D032, without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

/*
 * Standard font.
 */
extern char ohlfs12[][];

#import "ohlfs12.h"

/*
 * Framebuffer characteristics.
 */
#define FRAMEBUFFER_ADDRESS 0xa0000

/*
 * For VGA.
 */
#define VGA_TOTALWIDTH 640
#define VGA_HEIGHT 480
#define VGA_ROWBYTES 80
#define VGA_BANKBYTES 0x10000
#define VGA_LINESPERBANK (VGA_BANKBYTES / VGA_ROWBYTES)

/*
 * For SVGA.
 */
#define SVGA_TOTALWIDTH 1024
#define SVGA_HEIGHT 768
#define SVGA_ROWBYTES 128
#define SVGA_BANKBYTES 0x10000
#define SVGA_LINESPERBANK (SVGA_BANKBYTES / SVGA_ROWBYTES)

/*
 * Sizes (in pixels) for text and alert windows
 */
#define TEXT_WIN_WIDTH		600
#define TEXT_WIN_HEIGHT		450

#define ALERT_WIN_WIDTH		320
#define ALERT_WIN_HEIGHT	200

/*
 * Misc. constants.
 */
#define	TAB_SIZE		8		// in characters


/*
 * VGA Graphics Controller Port
 */

#define VGA_GC_ADDR		0x3CE
#define VGA_NUM_GC_REGS		9     	// number of graphics controller
					// registers to preserve
#define VGA_SEQ_ADDR		0x3C4
#define VGA_NUM_SEQ_REGS	5     	// number of sequencer
					// registers to preserve

/*
 * default graphics controller registers for mode 0x12
 */
static unsigned char defaultGCRegisters[] = {
	0x00, 0x0f, 0x00, 0x00, 0x00, 0x00, 0x05, 0x0f, 0xff
};

/*
 * Standard NeXT colors (set up by DPS driver)
 */

#define VGA_WHITE	3		
#define VGA_LTGRAY	2		
#define VGA_DKGRAY	1		
#define VGA_BLACK	0		

#endif	/* DRIVER_PRIVATE */
