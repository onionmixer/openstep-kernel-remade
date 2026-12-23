/*
 * driverkit/IODeviceKernPrivate.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IODeviceKernPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <driverkit/IODevice.h>
#import <objc/List.h>

@interface IODevice(kernelPrivate)

/*
 * A new class has been loaded into the kernel. Connect the new class
 * with all existing classes, probing as appropriate. Returns
 * IO_R_NO_DEVICE if no devices were instantiated, else returns IO_R_SUCCESS.
 */
+ (IOReturn)addLoadedClass : newClass
	       description : deviceDescription;
	     
/*
 * Probe for any indirect device classes in the system which are 
 * interested in connecting to a newly instantiated device of any kind.
 * Used only by -registerDevice.
 */
+(void)connectToIndirectDevices : newObject;

/*
 * Returns a list of the registered objects for the driver class.
 */
+ (List *)objectsForDriverClass : (Class *)driverClass;

- property_IODeviceClass:(char *)classes length:(unsigned int *)maxLen;
- property_IODeviceType:(char *)classes length:(unsigned int *)maxLen;

@end


