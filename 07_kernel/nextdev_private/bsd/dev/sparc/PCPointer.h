/*
 * bsd/dev/sparc/PCPointer.h - kernel-private header (plan 1065): the SPARC form of the 07 i386 header.
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PCPointer.h; kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/IODevice.h>
#import <driverkit/IODirectDevice.h>

int PCPatoi(char *p);

@interface PCPointer : IODirectDevice
{
    id target;			// Object to which we send events
}

// Public methods

+ (id) activePointerDevice;

- (BOOL)setEventTarget:eventTarget;
// Description:	Called to inform us where to send mouse events. The
//		supplied object must implement the PCPointerTarget protocol.

- (int)getResolution;
// Description:	Returns the resolution, in dots per inch, of the pointer.

- (BOOL)mouseInit:deviceDescription;
// Description:	Perform rodent specific initialization

// - (port_t) devicePort;
// Description:	Return the device port of the object.

@end

#endif	/* DRIVER_PRIVATE */
