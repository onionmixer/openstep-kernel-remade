/*
 * bsd/dev/sparc/BasicConsole.h - kernel-private header (plan 1068).
 *
 * Not in the OPENSTEP 4.2 SDK and not in the reference trees; the text is that
 * of bsd/dev/i386/BasicConsole.h of this repository (nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/BasicConsole.h; license judgement: D017).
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
