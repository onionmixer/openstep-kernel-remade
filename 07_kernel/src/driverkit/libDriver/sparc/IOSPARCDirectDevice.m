/*
 * IOSPARCDirectDevice.m (plan 1064).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "sparc/IOSPARCDirectDevice.m", 0xf00e4e24-0xf00e4e5c).
 * The text is nearly the same as Darwin 0.1
 * driverkit-1/libDriver/ppc/IOPPCDirectDevice.m; kept as project-authored
 * under D027/D030, without Darwin's notices (license judgement: D017).
 */

#import <driverkit/IODirectDevice.h>
#import <driverkit/IODirectDevicePrivate.h>
#import <driverkit/generalFuncs.h>
#import <driverkit/sparc/directDevice.h>

@interface IODirectDevice(SPARCPrivate)

- initSPARC;
- freeSPARC;

@end

struct _sparc_private {
    Arch	type;
};

@implementation IODirectDevice(SPARCPrivate)

- initSPARC
{
    	struct _sparc_private	*private;

	private = _busPrivate = (void *)IOMalloc(sizeof (*private));
	private->type = SPARC;
	
	return self;
}

- freeSPARC
{
    	struct _sparc_private	*private = _busPrivate;
	
	IOFree((void *)private, sizeof (*private));
	
	return self;
}

@end

@implementation IODirectDevice(IOSPARCDirectDevice)

@end
