/*
 * bsd/dev/i386/km.h - kernel-private header (plan 326, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/km.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/km.h; kept as project-authored under D030/D032,
 * without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <bsd/dev/i386/ConsoleSupport.h>

/*
 * Write message to console; create an alert panel if no text-type window
 * currently exists. Caller must call alert_done() when finished.
 * The height and width arguments are not used; they are provided for 
 * compatibility with the 68k version of alert().
 */
int alert(int width, 
	int height, 
	const char *title, 
	const char *msg, 
	int p1, 
	int p2, 
	int p3, 
	int p4, 
	int p5, 
	int p6, 
	int p7, 
	int p8);
int alert_done(void);

void DoAlert(const char *title, const char *msg);
int DoRestore(void);

/*
 * printf() a message to an an alert panel. Can be used any time after calling
 * alert().
 */
void aprint(const char *msg, 
	int p1, 
	int p2, 
	int p3, 
	int p4, 
	int p5, 
	int p6, 
	int p7, 
	int p8);

/*
 * Dump message log.
 */
void kmdumplog(void);

/*
 * Initialize the console enough for printf's to work. No text window will 
 * be created if booting in icon mode. Keyboard is not enabled. 
 */
void console_init(void);

void kmEnableAnimation(void);
void kmDisableAnimation(void);
void kmDrawGraphicPanel(GraphicPanelType panelType);
void kmGraphicPanelString(char *string);
const char *kmLocalizeString(const char *string);

int kmtrygetc(void);

#endif	/* DRIVER_PRIVATE */

