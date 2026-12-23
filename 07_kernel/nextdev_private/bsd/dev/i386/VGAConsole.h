/*
 * bsd/dev/i386/VGAConsole.h - kernel-private header (plan 337, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/BasicConsole.c, whose
 * object matches the original kernel bytes.  The text is nearly the same as
 * Darwin 0.1 kernel/bsd/dev/i386/VGAConsole.h; kept as project-authored under
 * D030/D032, without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import	<mach/boolean.h>
#import <driverkit/displayDefs.h>
#import	<bsd/dev/i386/ConsoleSupport.h>

extern IOConsoleInfo *VGAAllocateConsole(
    IODisplayInfo *display
);

extern IOConsoleInfo *SVGAAllocateConsole(
    IODisplayInfo *display
);

#endif	/* DRIVER_PRIVATE */
