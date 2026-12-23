/*
 * bsd/dev/i386/BasicConsole.h - kernel-private header (plan 326, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/km.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/BasicConsole.h; kept as project-authored under D030/D032,
 * without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

// Notes:
// * This module is the interface to a console implementation that writes
//   to a [CEV]GA in character mode. See ConsoleSupport.h for details.
// * The km driver should be the only client of this interface. It will
//   allocate a VGAConsole object initially using this mechanism. It will
//   get console objects for the rest of the displays using a method
//   in the class of the display.

#import	<mach/boolean.h>
#import	"ConsoleSupport.h"

extern IOConsoleInfo *BasicAllocateConsole();

typedef enum {
	L_ENGLISH = 0,
	L_FRENCH,
	L_GERMAN,
	L_SPANISH,
	L_ITALIAN,
	L_SWEDISH,
	L_JAPANESE,
	L_NUM_LANGUAGE
	} LANG_TYPE;
extern LANG_TYPE glLanguage;

#endif	/* DRIVER_PRIVATE */
