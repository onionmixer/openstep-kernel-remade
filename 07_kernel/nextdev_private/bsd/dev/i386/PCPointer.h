/*
 * bsd/dev/i386/PCPointer.h - kernel-private header (plan 304, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PCPointer.h; kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/IODevice.h>
#import <driverkit/IODirectDevice.h>

#define RESOLUTION "Resolution"
#define INVERTED "Inverted"

int PCPatoi(char *p);

@interface PCPointer : IODirectDevice
{
    id target;			// Object to which we send events
    unsigned resolution;	// dots per inch
    BOOL 	inverted;	// inverted direction axes?
@private
    int		_reserved[4];	// reserved for future expansion
}

// Public methods

+ (id) activePointerDevice;

- (BOOL)setEventTarget:eventTarget;
// Description:	Called to inform us where to send mouse events. The
//		supplied object must implement the PCPointerTarget protocol.

- (int)getResolution;
// Description:	Returns the resolution, in dots per inch, of the pointer.

- (BOOL) getInverted;
// Description: Returns whether or not the mouse should have its axes inverted

- (BOOL)mouseInit:deviceDescription;
// Description:	Perform rodent specific initialization

// - (port_t) devicePort;
// Description:	Return the device port of the object.

- (IOReturn)getIntValues:(unsigned *)parameterArray
    forParameter:(IOParameterName)parameterName count:(unsigned *)count;
- (IOReturn)setIntValues:(unsigned *)parameterArray
    forParameter:(IOParameterName)parameterName count:(unsigned)count;

@end

#endif	/* DRIVER_PRIVATE */
