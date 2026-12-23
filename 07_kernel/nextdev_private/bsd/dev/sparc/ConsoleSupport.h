/*
 * bsd/dev/sparc/ConsoleSupport.h - kernel-private header (plan 1058).
 *
 * Not in the OPENSTEP 4.2 SDK and not in the reference trees; the text is that of
 * 07_kernel/nextdev_private/bsd/dev/i386/ConsoleSupport.h (nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/ConsoleSupport.h); license judgement: D017.
 */

// Notes:
// * Every display object needs to be able to support console output. Also,
//   there is always VGA style console output available. Each display class
//   will need to implement the functions listed in the object defined below.
// * The km driver will get one of these objects ffrom the display be calling
//   a method in the display. The km driver can get a console object for the
//   VGA by calling VGAAllocateConsole().
//

#ifdef	DRIVER_PRIVATE

#import <bsd/dev/kmreg_com.h>

// Screen mode and window type.
typedef enum {
    SCM_UNINIT,			// uninitialized
    SCM_TEXT,			// verbose boot mode or runnning
				//   with no window server
    SCM_GRAPHIC,		// boot w/icons
    SCM_ALERT,			// temporary alert mode
    SCM_OTHER,			// screen owned by someone else
} ScreenMode;

/*
 * Arguments to kmDrawGraphicPanel().
 */
typedef enum {
    KM_PANEL_ERASE,		/* erase all panels */
    KM_PANEL_NS,		/* NEXTSTEP panel */
    KM_PANEL_ALERT		/* alert panel */
} GraphicPanelType;

struct ConsoleSize {
    unsigned short	rows;
    unsigned short	cols;
    unsigned short	pixel_width;
    unsigned short	pixel_height;
};

typedef struct _t_IOConsoleInfo {
    void (*Free)(struct _t_IOConsoleInfo *console);
    void (*Init)(
	struct _t_IOConsoleInfo *console,
	ScreenMode mode,
	boolean_t initScreen,
	boolean_t initWindow,
	const char *title);
    int (*Restore)(struct _t_IOConsoleInfo * console);
    int (*DrawRect)(
        struct _t_IOConsoleInfo * console, const struct km_drawrect *r);
    int (*EraseRect)(
        struct _t_IOConsoleInfo * console, const struct km_drawrect *r);
    void (*PutC)(struct _t_IOConsoleInfo *console, char c);
    void (*GetSize)(
	struct _t_IOConsoleInfo * console,
	struct ConsoleSize * size);
    void *priv;
} IOConsoleInfo;

#endif	/* DRIVER_PRIVATE */
