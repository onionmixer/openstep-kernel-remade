/*
 * driverkit/sparc/driverTypesPrivate.h - kernel-private header (plan 1058).
 *
 * Not in the OPENSTEP 4.2 SDK and not in the reference trees; found by <driverkit/machine/driverTypesPrivate.h>.
 * The two counts are those of _kern_IOGetDeviceConfig in the SPARC original (0xf0091014, 0xf009109c); the names are those of
 * the SPARC branch of driverServerXXX.m, the forms those of driverkit/i386/driverTypesPrivate.h (plan 1063).
 */

#import <driverkit/driverTypes.h>

#define IO_NUM_SPARC_INTERRUPTS		128
typedef int				IOSPARCInterruptList[IO_NUM_SPARC_INTERRUPTS];

#define IO_NUM_SPARC_MEMORY_RANGES	16
typedef IORange				IOSPARCMemoryRange;
typedef IOSPARCMemoryRange		IOSPARCMemoryMap[IO_NUM_SPARC_MEMORY_RANGES];
