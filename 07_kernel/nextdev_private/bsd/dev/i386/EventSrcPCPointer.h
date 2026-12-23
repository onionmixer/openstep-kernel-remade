/*
 * bsd/dev/i386/EventSrcPCPointer.h - kernel-private header (plan 304, D032).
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
#import <bsd/dev/i386/PCPointer.h>
#import <bsd/dev/i386/PCPointerDefs.h>

@interface EventSrcPCPointer : IOEventSource <PCPointerTarget>
{
@private
    id		deviceLock;		// Locks access to this device
    id		pointerDevice;		// Underlying PC pointer device
    ns_time_t 	lastTimestamp;		// Time of last pointer event (ns)
    unsigned	resolution;		// Pointer resolution
    int		resScaling;		// 256 * (72/resolution) - used to normalize to m68k mouse
    int		dxRemainder;		// fractional pixel movements
    int		dyRemainder;
    NXMouseButton	buttonMode;	// The "handedness" of the pointer
    NXMouseScaling	pointerScaling;	// Scaling table
    BOOL 	inverted;		// inverted directional axes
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
- (void)setResolution:(unsigned) res;
- (void)setInverted:(BOOL)flag;

@end

#endif	/* DRIVER_PRIVATE */

