/*
 * driverkit/IODeviceDescriptionPrivate.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver bus and display modules (plan 345) and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IODeviceDescriptionPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

@interface IODeviceDescription(Private)

- _initWithDelegate:delegate;
- _delegate;
- (void *)_fetchItemList:	list
	    returnedNum:	(unsigned int *)returnedNum;
- (void *)_fetchRangeList:	list
	    returnedNum:	(unsigned int *)returnedNum;

- lookUpProperty:(const char *)propertyName
	value:(unsigned char *)value
	length:(unsigned int *)length
	selector:(SEL)selector
	isString:(BOOL)isString;

- property_IODeviceClass:(char *)classes length:(unsigned int *)maxLen;
- property_IODeviceType:(char *)classes length:(unsigned int *)maxLen;
- (char *) nodeName;

@end

#define MEM_MAPS_KEY 		"Memory Maps"
#define IRQ_LEVELS_KEY		"IRQ Levels"

