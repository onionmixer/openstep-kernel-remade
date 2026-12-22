/*
 * autoconf_sparc.m (plan 1066).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * 0xf00c2f04-0xf00c3c88).  The text is nearly the same as Darwin 0.1
 * kernel/driverkit/i386/autoconf_i386.m with parts of
 * kernel/driverkit/ppc/autoconf_ppc.m; kept as project-authored under
 * D027/D030, without Darwin's notices (license judgement: D017).
 * 
 * parsenum() is that of driverkit/KernDeviceDescription.m (the same text;
 * from BSD's strtoul(), whose notice stands before it, D402).  Its place in this file is shown by the bytes.
 * That static_KERNBOOTSTRUCT is defined in this file is not shown by them.
 */

#import <mach/mach_types.h>
#import <kern/mach_header.h>

#import <machkit/NXLock.h>
#import <objc/List.h>
#import <driverkit/KernDeviceDescription.h>
#import <driverkit/KernStringList.h>
#import <driverkit/sparc/IOSPARCDeviceDescription.h>
#import <driverkit/IODeviceDescriptionPrivate.h>
#import <driverkit/IODirectDevice.h>
#import <driverkit/IODeviceKernPrivate.h>
#import <driverkit/IODeviceParams.h>
#import <driverkit/Device_ddm.h>
#import <driverkit/configTableKern.h>
#import <driverkit/KernDevice.h>
#import <driverkit/IOConfigTable.h>
#import <driverkit/driverTypesPrivate.h>
#import <driverkit/sparc/SPARCKernBus.h>
#import <driverkit/sparc/SPARCKernDeviceDescription.h>
#import <driverkit/autoconfCommon.h>
#import <machdep/sparc/kernBootStruct.h>

struct dev_info *findDeviceinfoForDevice(const char *name, int unit);

static void probe_indirect(const char **indirectNamep, id driverInstance);

static BOOL configureDriver(const char *configData);
const char *findBootConfigString(int n);
static void bootDriverInit(void);

id		defaultBus, defaultBusClass;
id		autoConfigTables;

/*
 * What the booter leaves, with the config tables of the drivers in the
 * kernel.
 */
KERNBOOTSTRUCT	static_KERNBOOTSTRUCT = {
	0,
	"rootdev=en",
	3,
	KERNBOOTMAGIC,
	0,
	0x1000000,
	"/mach_kernel",
	0x20000,
	0, 0, 0, 0, 0, 0, 0,
	{ { 0 } },
	{ 0 },
	"\"Boot Drivers\" = \"TYPE5Keyboard CG6FrameBuffer CG14FrameBuffer S24FrameBuffer\";"
	"\"Active Drivers\" = \"\";"
	"\"Kernel\" = \"/mach_kernel\";"
	"\"Kernel Flags\" = \"\";"
	"\"Boot Graphics\" = \"Yes\";"
	"\"Install Mode\" = \"No\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Driver Name\" = \"TYPE5Keyboard\";"
	"\"Family\" = \"Keyboard\";"
	"\"Instance\" = \"0\";"
	"\"Prom Name\" = \"pseudo\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"IRQ Levels\" = \"0x16\";"
	"\"Valid IRQ Levels\" = \"0x16\";"
	"\"Version\" = \"1.0\";"
	"\"Interface\" = \"10\";"
	"\"Handler ID\" = \"120\";"
	"\"Boot Driver\" = \"Yes\";"
	"\0"
	"\"Driver Name\" = \"SUNMouse\";"
	"\"Family\" = \"Pointing Device\";"
	"\"Instance\" = \"0\";"
	"\"Prom Name\" = \"pseudo\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"IRQ Levels\" = \"0x16\";"
	"\"Valid IRQ Levels\" = \"0x16\";"
	"\"Version\" = \"1.0\";"
	"\"Resolution\" = \"100\";"
	"\"Boot Driver\" = \"Yes\";"
	"\0"
	"\"Driver Name\" = \"CG6FrameBuffer\";"
	"\"Family\" = \"Display\";"
	"\"Instance\" = \"0\";"
	"\"Prom Name\" = \"cgsix\";"
	"\"Boot Driver\" = \"Yes\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Driver Name\" = \"SCSAController\";"
	"\"Family\" = \"SCSI\";"
	"\"Instance\" = \"0\";"
	"\"Version\" = \"1.0\";"
	"\"Prom Name\" = \"pseudo\";"
	"\0"
	"\"Title\" = \"Sun SS5 Audio\";"
	"\"Driver Name\" = \"SunSS5Audio\";"
	"\"Server Name\" = \"SunSS5Audio\";"
	"\"Family\" = \"Audio\";"
	"\"Instance\" = \"0\";"
	"\"Location\" = \"\";"
	"\"Prom Name\" = \"pseudo\";"
	"\"IRQ Levels\" = \"0x39\";"
	"\"Valid IRQ Levels\" = \"0x39\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Title\" = \"Sun DBRI Audio\";"
	"\"Driver Name\" = \"SunDbriAudio\";"
	"\"Server Name\" = \"SunDbriAudio\";"
	"\"Family\" = \"Audio\";"
	"\"Instance\" = \"0\";"
	"\"Location\" = \"\";"
	"\"Prom Name\" = \"pseudo\";"
	"\"IRQ Levels\" = \"0x39\";"
	"\"Valid IRQ Levels\" = \"0x39\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Driver Name\" = \"CG14FrameBuffer\";"
	"\"Family\" = \"Display\";"
	"\"Instance\" = \"0\";"
	"\"Prom Name\" = \"cgfourteen\";"
	"\"Boot Driver\" = \"Yes\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Driver Name\" = \"S24FrameBuffer\";"
	"\"Family\" = \"Display\";"
	"\"Instance\" = \"0\";"
	"\"Prom Name\" = \"SUNW,tcx\";"
	"\"Boot Driver\" = \"Yes\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Title\" = \"Sun Lance Ethernet\";"
	"\"Driver Name\" = \"SunLe\";"
	"\"Family\" = \"Network\";"
	"\"Instance\" = \"0\";"
	"\"Location\" = \"\";"
	"\"Prom Name\" = \"le\";"
	"\"IRQ Levels\" = \"0x26\";"
	"\"Valid IRQ Levels\" = \"0x26\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"Boot Driver\" = \"Yes\";"
	"\"Version\" = \"1.0\";"
	"\0"
	"\"Title\" = \"Sun Lance Ethernet\";"
	"\"Driver Name\" = \"SunLe\";"
	"\"Family\" = \"Network\";"
	"\"Instance\" = \"1\";"
	"\"Location\" = \"\";"
	"\"Prom Name\" = \"le\";"
	"\"IRQ Levels\" = \"0x26\";"
	"\"Valid IRQ Levels\" = \"0x26\";"
	"\"Share IRQ Levels\" = \"YES\";"
	"\"Boot Driver\" = \"Yes\";"
	"\"Version\" = \"1.0\";"
	"\0"
};

/*
 * Native indirect driver classes.
 */
char *indirectDevList[] = {
	"SCSIDisk",
	"SCSIGeneric",
	"IODiskPartition",
	NULL
};

/*
 * Pseudo device list.
 */
char *pseudoDevList[] = {
	"EventDriver",
	"kmDevice",
	NULL
};

#define SERVER_NAME_KEY		"Server Name"
#define CLASS_NAMES_KEY 	"Class Names"
#define DRIVER_NAME_KEY 	"Driver Name"
#define BUS_TYPE_KEY		"Bus Type"
#define DYNAMIC_KEY		"Dynamic"
#define PROM_NAME_KEY		"Prom Name"
#define INSTANCE_KEY		"Instance"
#define FAMILY_KEY		"Family"
#define BUS_FAMILY		"Bus"
#define KERN_BUS_FORMAT		"%sKernBus"
#define DEVICE_DESCR_FORMAT	"IO%sDeviceDescription"
#define DEFAULT_BUS		"SPARC"
#define BUILTIN_BUS_CLASS	"SPARCKernBus"
#define NAME_BUF_LEN		128


BOOL is_ISA;

#include <limits.h>

static inline BOOL
isupper(char c)
{
    return (c >= 'A' && c <= 'Z');
}

static inline BOOL
isalpha(char c)
{
    return ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z'));
}


static inline BOOL
isspace(char c)
{
    return (c == ' ' || c == '\t' || c == '\n' || c == '\12');
}

static inline BOOL
isdigit(char c)
{
    return (c >= '0' && c <= '9');
}

/*-
 * Copyright (c) 1990, 1993
 *	The Regents of the University of California.  All rights reserved.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. All advertising materials mentioning features or use of this software
 *    must display the following acknowledgement:
 *	This product includes software developed by the University of
 *	California, Berkeley and its contributors.
 * 4. Neither the name of the University nor the names of its contributors
 *    may be used to endorse or promote products derived from this software
 *    without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE REGENTS AND CONTRIBUTORS ``AS IS'' AND
 * ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED.  IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE
 * FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
 * DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS
 * OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
 * HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
 * LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
 * OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
 * SUCH DAMAGE.
 */

/*
 * Convert a string to an unsigned long integer.
 *
 * Ignores `locale' stuff.  Assumes that the upper and lower case
 * alphabets and digits are each contiguous.
 */
static
boolean_t
parsenum(nptr, endptr, result)
	const char *nptr;
	char **endptr;
	unsigned long *result;
{
	register const char *s = nptr;
	register unsigned long acc;
	register int c;
	register unsigned long cutoff;
	register int neg = 0, any, cutlim;
	int base = 0;

	/*
	 * See strtol for comments as to the logic used.
	 */
	do {
		c = *s++;
	} while (isspace(c));
	if (c == '-') {
		neg = 1;
		c = *s++;
	} else if (c == '+')
		c = *s++;
	if (c == '0' && (*s == 'x' || *s == 'X')) {
		c = s[1];
		s += 2;
		base = 16;
	}
	if (base == 0)
		base = c == '0' ? 8 : 10;
	cutoff = (unsigned long)ULONG_MAX / (unsigned long)base;
	cutlim = (unsigned long)ULONG_MAX % (unsigned long)base;
	for (acc = 0, any = 0;; c = *s++) {
		if (isdigit(c))
			c -= '0';
		else if (isalpha(c))
			c -= isupper(c) ? 'A' - 10 : 'a' - 10;
		else
			break;
		if (c >= base)
			break;
		if (any < 0 || acc > cutoff || acc == cutoff && c > cutlim)
			any = -1;
		else {
			any = 1;
			acc *= base;
			acc += c;
		}
	}
	if (any < 0)
		acc = ULONG_MAX;
	else if (neg)
		acc = -acc;
	if (endptr != 0)
		*endptr = any ? s - 1 : (char *)nptr;
	if (result != 0)
		*result = acc;
	return ((any > 0)? TRUE: FALSE);
}

static BOOL
versionIsOK(const char *serverName)
{
    return YES;
}

/*
 * Eventually, this routine will only initialize the boot device(s) per 
 * input from the booter via KERNBOOTSTRUCT. 
 * For now, configure all native devices enumerated in the various
 * tables in device_configuration.c.
 */
void
probeNativeDevices(void)
{
	int		i;
	const char	*config;
	IOConfigTable	*configTable = nil;
	const char	*family, *busName;
	char		*nameBuf;
	id		busClass;
	BOOL		gotBuiltinBus = NO;

	autoConfigTables = [[List alloc] init];

	//
	// Initialize drivers and modules loaded by booter.
	
	bootDriverInit();

	nameBuf = (char *)IOMalloc(NAME_BUF_LEN);

	//
	// Find all bus drivers.
	//
	for(i=1; ; i++) {
		config = findBootConfigString(i);
		if(config == NULL) {
			break;
		}
		configTable = [IOConfigTable newForConfigData:config];
		family = [configTable valueForStringKey:FAMILY_KEY];
		if (family && strcmp(family, BUS_FAMILY) == 0) {
		    busName = [configTable valueForStringKey:BUS_TYPE_KEY];
		    sprintf(nameBuf, KERN_BUS_FORMAT, busName);
		    if (strcmp(nameBuf, BUILTIN_BUS_CLASS) == 0)
			gotBuiltinBus = YES;
		    busClass = objc_getClass(nameBuf);
		    (void)[busClass probeBus:configTable];
		}
		if (family)
		    [configTable freeString:family];
	}
	
	if (gotBuiltinBus == NO) {
		busClass = objc_getClass(BUILTIN_BUS_CLASS);
		(void)[busClass probeBus:nil];
	}

	defaultBusClass = [KernBus lookupBusClassWithName:DEFAULT_BUS];	// XXX
	if (defaultBusClass == nil) {
		sprintf(nameBuf, "Missing %s kernel bus class", DEFAULT_BUS);
		panic(nameBuf);
	}
	defaultBus = [KernBus lookupBusInstanceWithName:DEFAULT_BUS busId:0];
	
	printf("DriverKit version %d\n",[IODevice driverKitVersion]);

	/*
	 * Configure all devices for which the booter has given us config info.
	 * The zeroth config string is the system config table.
	 */
	for(i=1; ; i++) {
		config = findBootConfigString(i);
		if(config == NULL) {
			break;
		}
	   	configureDriver(config);
	}
	IOFree(nameBuf, NAME_BUF_LEN);
}


@protocol OldProbeMethods
+ probe;
+ probe:(int)a deviceMaster:(port_t) b;
@end

/* 
 * Called from MD probeNativeDevices() and from configureThread(), the
 * IOTask version of IOProbeDriver().
 *
 * Given a class name and an ASCII representation of a config file,
 * create a kern_dev and an IODeviceDescription and probe the class. 
 * This is used both at boot time - for the boot device and (temporarily) 
 * any native drivers with static config tables - and by IOProbeDriver().
 * 
 * Returns YES if driver was started successfully, else returns NO.
*/
static BOOL
configureDriver(
    const char *configData
)
{
	const char	*className, *classNames;
	KernStringList  *classNameList = nil;
	const char	*serverName = NULL;
	IOConfigTable	*configTable = nil;
	Class		theClass;
	id		deviceDescription = nil;
	id		device = nil;
	id		ioDeviceDescription = nil;
	IOReturn	drtn;
	int		index, classesLoaded, version;
	BOOL		versionChecked = NO;
	const char	*busType, *busTypeString;
	char		*nameBuf;
	id		busClass, busDescriptionClass;
	const char	*dynamic, *promName;
	BOOL		isPseudo = NO;
	struct dev_info	*devinfo = NULL;
	char		*instance;
	int		unit = 0;

	nameBuf = (char *)IOMalloc(NAME_BUF_LEN);
	
	configTable = [IOConfigTable newForConfigData:configData];

	serverName = [configTable valueForStringKey:SERVER_NAME_KEY];
	
	/*
	 * A placeholder config table of a dynamically configured device.
	 */
	if ((dynamic = [configTable valueForStringKey:DYNAMIC_KEY])) {
	    if (*dynamic == 'Y' || *dynamic == 'y') {
		[autoConfigTables addObject:configTable];
		[configTable freeString:dynamic];
		return YES;
	    } else {
		[configTable freeString:dynamic];
	    }
	}

	promName = [configTable valueForStringKey:PROM_NAME_KEY];
	if (promName == NULL)
	    isPseudo = YES;
	else if (strcmp(promName, "pseudo") == 0)
	    isPseudo = YES;

	classNames = (char *)[configTable valueForStringKey:CLASS_NAMES_KEY];
	if (classNames == NULL)
	    classNames = (char *)[configTable 
				     valueForStringKey:DRIVER_NAME_KEY];
	classNameList = [[KernStringList alloc]
			    initWithWhitespaceDelimitedString:classNames];
	IOFree(classNames, strlen(classNames) + 1);
	busTypeString = [configTable valueForStringKey:BUS_TYPE_KEY];
	if (busTypeString == NULL || *busTypeString == '\0')
	    busType = DEFAULT_BUS;
	else
	    busType = busTypeString;

	sprintf(nameBuf, KERN_BUS_FORMAT, busType);
	busClass = objc_getClass((const char *)nameBuf);
	if (busClass == nil)
	    busClass = defaultBusClass;

	instance = (char *)[configTable valueForStringKey:INSTANCE_KEY];
	if (instance) {
	    if (parsenum(instance, &instance, (unsigned long *)&unit)) {
		if (unit > 1)
		    unit = 0;
	    } else
		unit = 0;
	} else
	    unit = 0;

	classesLoaded = 0;
	for (index = 0; index < [classNameList count]; index++) {
	    className = [classNameList stringAt:index];
	    theClass = objc_getClass(className);

	    if (theClass == nil) {
		    IOLog("configureDriver: "
		          "driver class '%s' was not loaded\n", className);
		    if (serverName)
			IOLog("Driver %s could not be configured\n",
				serverName);
		    goto abort;
	    }
	    
	    if (versionChecked == NO) {
		/*
		 * Right now, if serverName is NULL, that means the driver
		 * is compiled into the kernel, so don't check the version.
		 * This may change later, however.
		 */
    
		if (serverName != NULL) {
		    if (versionIsOK(serverName) == NO)
			goto abort;
		}
		versionChecked = YES;
	    }

	    /*
	     * Check to see if bus wants to configure driver itself.
	     */
	    if ([busClass configureDriverWithTable:configTable]) {
		classesLoaded = 1;
		/* Return success. */
		break;
	    }
	    
	    /*
	     *  Depending on the deviceStyle, we either make
	     *  an DeviceDescription or the bus type device description.
	     */
	    switch ([theClass deviceStyle]) {
		case IO_DirectDevice:
		    deviceDescription = [busClass
			deviceDescriptionFromConfigTable:configTable];	
    
		    if (deviceDescription == nil) {
			    IOLog("configureDriver: initFromConfigTable "
					"failed for class %s\n", className);
				goto abort;
		    }
		    
		    if ([deviceDescription bus] == nil) {
			[deviceDescription setBus:defaultBus];
		    }

		    if (!isPseudo) {
			devinfo = findDeviceinfoForDevice(promName, unit);
			if (devinfo == NULL) {
			    IOLog("configureDriver: could not find device "
				  "info for %s\n of class %s\n",
				  promName, className);
				goto abort;
			}
			[deviceDescription addDeviceInfo:devinfo];
		    }
		    
		    if ([[deviceDescription bus] allocateResourcesForDeviceDescription:
				    deviceDescription] == nil) {
			    IOLog("configureDriver: could not allocate "
				  "resources for class %s\n", className);
				goto abort;
		    }

		    device = [[KernDevice alloc]
		    	initWithDeviceDescription:deviceDescription];
    
		    if (device == nil) {
			    IOLog("configureDriver: initFromDeviceDescription "
					"failed for class %s\n", className);
				goto abort;
		    }
		    
		    [deviceDescription setDevice:device];
		    
		    sprintf(nameBuf, "IO%sDeviceDescription", busType);
		    busDescriptionClass = objc_getClass((const char *)nameBuf);

		    ioDeviceDescription = [[busDescriptionClass alloc]
			_initWithDelegate:deviceDescription];
			
		    if (ioDeviceDescription == nil) {
		    		goto abort;
		    }
				
		    [ioDeviceDescription 
		    		setDevicePort:create_dev_port(device)];
		    [ioDeviceDescription
				setDeviceInfo:(unsigned int)devinfo];
		    break;
    
		case IO_IndirectDevice:
		case IO_PseudoDevice:
		    deviceDescription = [[KernDeviceDescription alloc]
					    initFromConfigTable:configTable];
		    if (deviceDescription == nil) {
			    goto abort;
		    }
		    
		    ioDeviceDescription = [[IODeviceDescription alloc]
		    	_initWithDelegate:deviceDescription];
			
		    if (ioDeviceDescription == nil)
		    		goto abort;

		    break;

		default:
		    IOLog("Invalid style for class %s", className);
		    goto abort;
	    }
    
	    /*
	     *  Now that we have a valid device description for the device,
	     *  probe the sucker.
	     */
	    if (![theClass respondsTo:@selector(probe:)]) {
		    IOLog("configureDriver: Class %s does not respond "
		          "to probe:\n", className);
		    continue;
	    }
    
	    if (
		[IODevice addLoadedClass:theClass 
			    description:ioDeviceDescription] == IO_R_SUCCESS) {
		    classesLoaded++;
	    }
	}

	/*
	 * Only free resources if there was a fatal error before
	 * addLoadedClass: was called, because the class may cache
	 * the device description and config table for later use.
	 */
	IOFree(nameBuf, NAME_BUF_LEN);
	[classNameList free];
	if (serverName)
	    [configTable freeString:serverName];
	if (busTypeString)
	    [configTable freeString:busTypeString];
	if (classesLoaded)
	    return YES;
	else {
	    if (configTable)
		[configTable free];
	    if (ioDeviceDescription)
		[ioDeviceDescription free];
	    if (deviceDescription)
		[deviceDescription free];
	    if (device)
		[device free];
	    return NO;
	}

abort:
	if (serverName)
		[configTable freeString:serverName];
	if (busTypeString)
		[configTable freeString:busTypeString];
	if (configTable)
		[configTable free];

	if (ioDeviceDescription) {
		[ioDeviceDescription free];
	}
	if (deviceDescription) {
		[deviceDescription free];
	}
	if (device) {
		[device free];
	}

	return NO;
}


/*
 * probe all indirect drivers associated with specified driver.
 * As of mk-149.10, this is only used for IdeDisk.
 */
static void
probe_indirect(const char **indirectNamep, id driverInstance)
{
	id driverClass;
	
	if(indirectNamep == NULL) {
		return;
	}
	for(;  *indirectNamep; indirectNamep++) {
		driverClass = objc_getClass(*indirectNamep);
		if(driverClass == nil) {
			printf("probe_indirect: Class %s does not exist\n",
				*indirectNamep);
			continue;
		}
		if(![driverClass respondsTo:@selector(probe:)]) {
			printf("probe_indirect: Class %s does not respond to"
				" probe:\n", *indirectNamep);
			continue;
		}

		[driverClass probe:driverInstance]; 
	}
}

/*
 *  Configure a driver based on some config information.  This is really just
 *  a wrapper around configureDriver that runs in its own thread, and needs to
 *  be called in the IOTask context.
 */
void
configureThread(struct probeDriverArgs *args)
{
	args->rtn = configureDriver(args->configData);
	
	/*
	 * Notify parent that we're finished, then terminate.
	 */
	[args->waitLock lock];
	[args->waitLock unlockWith:YES];
	IOExitThread();
}

/*
 * Perform machine dependent hardware probe/config.
 */
void probeHardware(void)
{
}

/*
 * Start up all non-native direct drivers. Called after probeHardware(). 
 */
void probeDirectDevices(void)
{
	/* nope */
}

/*
 * Obtain n'th string in KERNBOOSTRUCT.config[]. Returns pointer to desired
 * string if found, else returns NULL.
 * KERNBOOTSTRUCT.config is a set of contiguous strings, NULL separated. 
 * The end of the list is delineated by a double NULL.
 */
const char *findBootConfigString(int n)
{
	KERNBOOTSTRUCT *kernBootStruct = KERNSTRUCT_ADDR;
	int stringsFound;
	const char *cp = kernBootStruct->config;
	int currentIndex = 0;
	int length;
	
	if(*cp == '\0') {
		IOLog("WARNING: No config table in KERNBOOTSTRUCT!\n");
		return NULL;
	}
	for(stringsFound=0; stringsFound<n; stringsFound++) {
		length = strlen(cp);
		currentIndex += (length + 1);
		cp += (length + 1);
		if( (length == 0) || 
		    (currentIndex > CONFIG_SIZE) ||
		    (*cp == '\0')) {
			/*
			 * Explicit end of list or beyond boundary.
			 */
			return NULL;
		}
	}
	return cp;
}


static void
bootDriverInit(void)
{
    KERNBOOTSTRUCT *bootstruct = KERNSTRUCT_ADDR;
    int i;
    struct mach_header *hdr;
    
    for (i = 0; i < bootstruct->numBootDrivers; i++) {
	hdr = (struct mach_header *)bootstruct->driverConfig[i].address;
	(void)objc_registerModule(hdr, 0);
    }
}

/*
 * Configure the audio driver from its config table.
 */
BOOL
my_audio_config(const char *configData)
{
    return configureDriver(configData);
}
