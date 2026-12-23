/*
 * driverkit/SCSIGenericPrivate.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/SCSIGenericPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef	_DRIVERKIT_SCSIGENERICPRIVATE_H_
#define _DRIVERKIT_SCSIGENERICPRIVATE_H_

#import <driverkit/IODevice.h>
#import <driverkit/return.h>
#import <driverkit/scsiTypes.h>

#define NUM_SG_DEV	4

/*
 * Globals in SCSIGenericKern.m.
 */
extern id sgIdMap[NUM_SG_DEV];

#endif	_DRIVERKIT_SCSIGENERICPRIVATE_H_
