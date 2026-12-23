/*
 * bsd/dev/i386/FBConsole.h - kernel-private header (plan 347, D030/D032).
 *
 * Needed by libDriver Kernel/IOFrameBufferDisplay.m (plan 347), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/FBConsole.h; kept as project-authored under D030/D032,
 * without Darwin's notices (license judgement: D017).
 */

// Notes:
// * This module is the interface to a console implementation that writes
//   to a raw frame buffer. If you have such a device, you can use this
//   code to help implement your console support.
// * Currently we support 16 and 32 bpp displays.

#ifdef	DRIVER_PRIVATE

#import	<mach/boolean.h>
#import <driverkit/displayDefs.h>
#import	<bsd/dev/i386/ConsoleSupport.h>

extern IOConsoleInfo *FBAllocateConsole(IODisplayInfo *display);

#endif	/* DRIVER_PRIVATE */
