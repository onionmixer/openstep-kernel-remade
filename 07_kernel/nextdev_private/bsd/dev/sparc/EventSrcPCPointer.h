/*
 * bsd/dev/sparc/EventSrcPCPointer.h - kernel-private header (plan 1065): the SPARC form of the 07 i386 header.
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/EventSrcPCPointer.h; kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/IOEventSource.h> 
#import <driverkit/eventProtocols.h> 
#import <bsd/dev/ev_types.h>
#import <bsd/dev/sparc/PCPointer.h>
#import <bsd/dev/sparc/PCPointerDefs.h>

@interface EventSrcPCPointer : IOEventSource <PCPointerTarget>
{
@private
    id		deviceLock;		// Locks access to this device
    id		pointerDevice;		// Underlying PC pointer device
    unsigned	lastPointerEvent;	// Time of last pointer event (2**24 ns)
    unsigned	resolution;		// Pointer resolution
    NXMouseButton	buttonMode;	// The "handedness" of the pointer
    NXMouseScaling	pointerScaling;	// Scaling table
}

+ probe;		// Our factory method
- init;
- free;
- (IOReturn)getIntValues:(unsigned *)parameterArray
	forParameter:(IOParameterName)parameterName
	count:(unsigned int *)count;
- (IOReturn)setIntValues:(unsigned *)parameterArray
	forParameter:(IOParameterName)parameterName
	count:(unsigned int)count;

@end

#endif	/* DRIVER_PRIVATE */

