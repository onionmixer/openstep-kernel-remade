/*
 * TYPE5Keyboard.h (plan 1068): the SPARC form.
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "bsd/dev/sparc/TYPE5Keyboard.m", ivars and methods of its ObjC records).
 * The text is nearly the same as Darwin 0.1 kernel/bsd/dev/i386/PS2Keyboard.h;
 * kept as project-authored under D027/D030, without Darwin's notices (license
 * judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/IODevice.h>
#import <driverkit/IODirectDevice.h>
#import <bsd/dev/i386/PCKeyboardDefs.h>

@interface TYPE5Keyboard : IODirectDevice <PCKeyboardExported>
{
@private
    port_set_name_t	portSet;
    unsigned char	lastSent;
    unsigned char	extendCount;
    unsigned		interfaceId;    // see NXEventSystemDevice struct
    unsigned		handlerId;      // in ev_types.h

    // Info about the mouse object we are associated with
    id			mouseObject;
    port_t		mouseIntPort;
    
    // Device ownership stuff
    id			_owner;
    id			_desiredOwner;
    id			_ownerLock;
    			// NXLock; protects _owner and	desiredOwner
}

// Public methods
- (int)attachMouse:mouseObj withPort:(port_t)mousePort;
- (void)detachMouse;
- (int)interfaceId;
- (int)handlerId;

// Description:	Return the device port of the object.

- (void)setAlphaLockFeedback:(BOOL)locked;

- (IOReturn)becomeOwner		: client;
- (IOReturn)relinquishOwnership	: client;
- (IOReturn)desireOwnership	: client;

@end

#endif	/* DRIVER_PRIVATE */

