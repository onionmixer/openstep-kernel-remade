/*
 * driverkit/volCheck.h - driverkit private header (plan 317, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by volCheck.m, whose object matches
 * the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/volCheck.h; kept as project-authored under D030, without Darwin's
 * notices (license judgement: D017).
 */

 
#import <driverkit/IODisk.h>
#import <kernserv/insertmsg.h>

/*
 * One-time only initialization.
 */
void volCheckInit();

/*
 * Register a removable media drive.
 */
void volCheckRegister(id diskObj,
	dev_t blockDev,
	dev_t rawDev);
	
/*
 * Unregister a removable media drive. This probably should never happen,
 * at least not in the kernel...
 */
void volCheckUnregister(id diskObj);

/*
 * Request a "please insert disk" panel.
 */
void volCheckRequest(id diskObj,		// requestor
	int diskType);				// PR_DRIVE_FLOPPY, etc.
	

/*
 * Notify volCheck thread that specified device is in a "disk ejecting" state.
 */
void volCheckEjecting(id diskObj,
	int diskType);				// PR_DRIVE_FLOPPY, etc.

/*
 * Notify volCheck that disk has gone not ready. Typically called on
 * gross error detection.
 */
void volCheckNotReady(id diskObj);

/*
 * Some #defines from voldev.h and insertmsg.h, files which we can't import
 * in user mode...
 */

/*
 * p2 values for PR_PT_DISK_NUM / PR_PT_DISK_LABEL
 */
#define PR_DRIVE_FLOPPY         0       	/* floppy disk */
#define PR_DRIVE_OPTICAL        1       	/* OMD-1 (5.25") optical */
#define PR_DRIVE_SCSI           2       	/* removable SCSI disk */

