/*
 * IOSPARCDeviceDescription.m (plan 1064).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "sparc/IOSPARCDeviceDescription.m", 0xf00e4e5c-0xf00e4e7c)
 * and the declarations of the SDK header it imports.
 */

#import <driverkit/sparc/IOSPARCDeviceDescription.h>

@implementation IOSPARCDeviceDescription

- (unsigned int)getDeviceInfo
{
	return (unsigned int)_device_info;
}

- setDeviceInfo:(unsigned int)devinfo
{
	_device_info = (id)devinfo;

	return self;
}

@end
