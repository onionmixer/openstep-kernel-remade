/*
 * driverkit/IODisplayPrivate.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver bus and display modules (plan 345) and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IODisplayPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef	__IODISPLAYPRIVATE_H__
#define __IODISPLAYPRIVATE_H__

#ifndef DRIVER_PRIVATE
#define DRIVER_PRIVATE 1
#endif

#import <driverkit/IODisplay.h>

#ifdef hppa
#import	<bsd/dev/hppa/ConsoleSupport.h>
#elif sparc
#import	<bsd/dev/sparc/ConsoleSupport.h>
#elif ppc
#import	<bsd/dev/ppc/ConsoleSupport.h>
#else
#import	<bsd/dev/i386/ConsoleSupport.h>
#endif

@interface IODisplay (_IODisplayPrivate)

/* Allocate a console support info structure based on this display.
 * This structure, and the functions in it, are used to display alert
 * and console windows.
 */
- (IOConsoleInfo *)allocateConsoleInfo;
@end

#endif	/* __IODISPLAYPRIVATE_H__ */
