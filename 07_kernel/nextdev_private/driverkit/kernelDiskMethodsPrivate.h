/*
 * driverkit/kernelDiskMethodsPrivate.h - driverkit private header (plan 316, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by IODiskPartition.m, whose object matches
 * the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/kernelDiskMethodsPrivate.h; kept as project-authored under D030, without Darwin's
 * notices (license judgement: D017).
 */

#import <driverkit/return.h>
#import <driverkit/IODisk.h>

@interface IODisk(kernelDiskMethodsPrivate)

/*
 * Register either a LogicalDisk or a DiskObject subclass with the owner's
 * IODevAndIdInfo array.
 */
- (void)registerUnixDisk 		:(int) partition;

- (void)unregisterUnixDisk		:(int) partition;


@end

