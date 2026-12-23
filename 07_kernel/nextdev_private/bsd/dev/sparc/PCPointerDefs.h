/*
 * bsd/dev/sparc/PCPointerDefs.h - kernel-private header (plan 1065): the SPARC form of the 07 i386 header.
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PCPointerDefs.h; kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

// TO DO:
//
// NOTES:
// * This module defines types and protocols for use by PCPointer clients.
//

#ifdef	DRIVER_PRIVATE

//
// The following structure defines an event on the pointer.
// We pass events of this form to the object registered as
// our event target.
//
typedef struct _t_PCPointerEvent {
    ns_time_t timeStamp;	// When did this event happen
    union {
	unsigned char buf[4];
	struct {
	    unsigned int pad:6;
	    unsigned int rightButton:1;
	    unsigned int leftButton:1;
	    int dx:8;
	    int dy:8;
	} values;
    } data;
} PCPointerEvent;


//
// The following protocol must be implemented by any class that wishes to
// receive pointer events. When such a class wishes to receive events it
// invokes the setEventTarget: method of the PCPointer instance specifying
// itself as the target. When the PCPointer instance has an event to dispatch,
// it will invoke the dispatchMouseEvent: method defined in this protocol.
//
@protocol PCPointerTarget

- (void)dispatchPointerEvent:(PCPointerEvent *)event;

@end

#endif	/* DRIVER_PRIVATE */
