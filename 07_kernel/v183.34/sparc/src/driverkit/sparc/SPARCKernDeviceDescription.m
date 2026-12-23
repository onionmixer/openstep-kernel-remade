/*
 * SPARCKernDeviceDescription.m (plan 1066).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * 0xf00c4388-0xf00c4620).  No reference tree has this module; the static
 * function has no symbol in the original, its name is provisional.
 * allocateResourcesForKey: and parseIntrResourceByKey: have the shape of
 * allocateResourcesForKey: and _parseItemResourceByKey:value: of the superclass
 * in KernDeviceDescription.m, whose text is nearly the same as Darwin 0.1
 * kernel/driverkit/KernDeviceDescription.m (D030).
 */

#import <mach/mach_types.h>

#import <objc/List.h>
#import <driverkit/sparc/SPARCKernBus.h>
#import <driverkit/sparc/SPARCKernDeviceDescription.h>

static BOOL
isIRQKey(const char *key)
{
    return (strcmp(key, IRQ_LEVELS_KEY) == 0);
}

@implementation SPARCKernDeviceDescription

- allocateResourcesForKey:(const char *)aKey
{
    const char		*value, *promName;
    BOOL		isPseudo;
    id			resources;

    value = [self stringForKey:aKey];
    promName = [self stringForKey:"Prom Name"];
    if (promName)
	isPseudo = (strcmp(promName, "pseudo") == 0);
    else
	isPseudo = YES;

    if (!isIRQKey(aKey) && !value)
	return self;

    if (isIRQKey(aKey) == YES && !isPseudo)
	resources = [self parseIntrResourceByKey:aKey];
    else
	return [super allocateResourcesForKey:aKey];

    if (resources == nil)
	return nil;

    [self setResources:resources forKey:aKey];
    return self;
}

- parseIntrResourceByKey:(const char *)aKey
{
    char		buf[128];
    struct dev_info	*devinfo = (struct dev_info *)_devinfo;
    id			resource, list, item;
    int			irq;

    resource = [[self bus] _lookupResourceWithKey:aKey];
    if (resource == nil) {
	printf("%s: Couldn't locate resource object\n", aKey);
	return nil;
    }

    list = [[List alloc] init];

    if (devinfo->devi_intr == NULL) {
	printf("%s: Couldn't locate irq level in device info(intr struct null)\n",
		aKey);
	return nil;
    }
    irq = devinfo->devi_intr->int_pri;

    if ([[[self bus] class] isIRQshared:irq])
	item = [resource shareItem:irq];
    else
	item = [resource reserveItem:irq];

    if ([list addObject:item] == nil) {
	printf("%s: Couldn't reserve %d\n", aKey, irq);
	return [[list freeObjects] free];
    }

    return list;
}

- addDeviceInfo:(struct dev_info *)devinfo
{
    _devinfo = (id)devinfo;
    return self;
}

- (struct dev_info *)getDeviceInfo
{
    return (struct dev_info *)_devinfo;
}

@end
