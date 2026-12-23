/*
 * SUNMouse.h (plan 1068): the SPARC form.
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "bsd/dev/sparc/SUNMouse.m", ivars and methods of its ObjC records).
 * No reference tree has this class; the form is that of PCPointer.h and is near
 * Darwin 0.1 kernel/bsd/dev/ppc/PPCMouse.h (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <bsd/dev/sparc/PCPointer.h>
#import <bsd/dev/sparc/TYPE5Keyboard.h>

@interface SUNMouse : PCPointer
{
@private
    TYPE5Keyboard	*kbdDevice;
    port_set_name_t	portSet;
    int			resolution;
}

- (BOOL)mouseInit:deviceDescription;
- free;
- (int)getResolution;

@end

#endif	/* DRIVER_PRIVATE */
