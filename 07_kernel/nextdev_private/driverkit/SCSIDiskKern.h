/*
 * driverkit/SCSIDiskKern.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/SCSIDiskKern.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef	_BSD_DEV_M88K_SCSIDISKKERN_H_
#define _BSD_DEV_M88K_SCSIDISKKERN_H_

#import <sys/types.h>
#import <sys/buf.h>
#import <objc/objc.h>
#import <sys/uio.h>

#define	SD_UNIT(dev)		(minor(dev) >> 3) 
#define	SD_PART(dev)		(minor(dev) & 0x7)	
#define NUM_SD_DEV		16
#define NUM_SD_PART		8		// probably too big...
#define SD_LIVE_PART		(NPART-1)

typedef struct {
	/*
	 * One per unit. Note that the physDevice (live partition), the raw
	 * device, and the block devices for a given disk all share the 
	 * same physbuf. Block devices don't use physbuf; arbitration for
	 * access to physbuf by the raw and live devices is done by physio().
	 */
	struct buf 	*physbuf;		/* for phys I/O */
	
} SCSIDisk_dev_t;

extern void sd_init_idmap();
extern IODevAndIdInfo *sd_idmap();

#endif	_BSD_DEV_M88K_SCSIDISKKERN_H_
