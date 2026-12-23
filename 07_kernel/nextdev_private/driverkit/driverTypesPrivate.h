/*
 * driverkit/driverTypesPrivate.h - kernel-private header (plan 344, D030).
 *
 * Needed by the kernel-tree MIG server driverkit/driverServerServer.c and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/driverTypesPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef	_DRIVERKIT_DRIVERTYPES_PRIVATE_
#define _DRIVERKIT_DRIVERTYPES_PRIVATE_

typedef port_t IODevicePort;

/*
 * Config data passsed to _IOProbeDriver().
 */
#define IO_CONFIG_TABLE_SIZE	(4 * 1024)
typedef unsigned char 	IOConfigData[IO_CONFIG_TABLE_SIZE];

/*
 * Pull in machine specific stuff.
 */

#import <driverkit/machine/driverTypesPrivate.h>

#endif	_DRIVERKIT_DRIVERTYPES_PRIVATE_
