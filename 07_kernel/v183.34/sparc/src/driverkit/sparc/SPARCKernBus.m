/*
 * SPARCKernBus.m (plan 1066).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * 0xf00c3c88-0xf00c4388).  Large parts are nearly the
 * same as Darwin 0.1 kernel/driverkit/ppc/PPCKernBus.m.
 * SPARCKernBusInterruptDispatch() is adapted from KernBusInterruptDispatch()
 * of kernel/driverkit/KernBusInterrupt.m: the locking and the loop are the
 * same, but it stops at the first handler that takes the interrupt and
 * returns that result (measured in plan 1110; D030).
 */

#import <mach/mach_types.h>

#import <objc/List.h>
#import <driverkit/KernLock.h>
#import <driverkit/sparc/SPARCKernBus.h>
#import <driverkit/sparc/SPARCKernDeviceDescription.h>
#import <driverkit/KernBusInterruptPrivate.h>
#import <driverkit/KernDevice.h>
#import <kernserv/sparc/spl.h>

extern struct dev_info	*top_devinfo;

extern void	addintr();
extern void	walk_devs();

int		SPARCKernBusInterruptDispatch(void *_interrupt, void *state);

@implementation SPARCKernBusInterrupt

- initForResource:	resource
	item:		(unsigned int)item
	shareable:	(BOOL)shareable
{
    [super initForResource:resource item:item shareable:shareable];

    _SPARCLock = [[KernLock alloc] initWithLevel:IPLHIGH];
    _priorityLevel = IPLDEVICE;

    return self;
}

- free
{
    [_SPARCLock free];
    return [super free];
}

- attachDeviceInterrupt:	interrupt
{
    int			irq = [self item];

    if (!interrupt)
	return nil;

    [_SPARCLock acquire];

    [super attachDeviceInterrupt:interrupt];
    _irqAttached = YES;

    [_SPARCLock release];

    return self;
}

- attachDeviceInterrupt:	interrupt
		atLevel: 	(int)level
{
    int			irq = [self item];

    if (!interrupt)
	return nil;

    [_SPARCLock acquire];

    _priorityLevel = level;

    [super attachDeviceInterrupt:interrupt];
    _irqAttached = YES;

    [_SPARCLock release];

    return self;
}

- detachDeviceInterrupt:	interrupt
{
    int			irq = [self item];

    [_SPARCLock acquire];

    [super detachDeviceInterrupt:interrupt];
    _irqAttached = NO;

    [_SPARCLock release];

    return self;
}

- suspend
{
    int			irq = [self item];

    [_SPARCLock acquire];

    [super suspend];

    if (_irqEnabled)
	_irqEnabled = NO;

    [_SPARCLock release];

    return self;
}

- resume
{
    int			irq = [self item];

    [_SPARCLock acquire];

    if ([super resume] && !_irqEnabled) {
	addintr(irq, SPARCKernBusInterruptDispatch, 0, 0, self, 0);
	_irqEnabled = YES;
    }

    [_SPARCLock release];

    return self;
}

@end

/*
 * Count the devices of each interrupt level.
 */
int
checkSharedIrqLevels(struct dev_info *dip, unsigned char *levels)
{
    int			level;

    if (dip == NULL || dip->devi_intr == NULL)
	return 0;

    level = dip->devi_intr->int_pri & 0x7f;
    if (level == 0)
	return 0;

    levels[level]++;
    return 1;
}

@implementation SPARCKernBus

static id		sparcBuses;

static const char *resourceNameStrings[] = {
    IRQ_LEVELS_KEY,
    DMA_CHANNELS_KEY,
    MEM_MAPS_KEY,
    IO_PORTS_KEY,
    NULL
};

+ initialize
{
    [self registerBusClass:self name:"SPARC"];
    sparcBuses = [[List alloc] init];
    return self;
}

+ (BOOL)isIRQshared:(unsigned int)irq
{
    return [[sparcBuses objectAt:0] isIRQshared:irq];
}

- init
{
    int			i;

    [super init];

    for (i = 0; i < IO_NUM_SPARC_INTERRUPTS; i++)
	_sharedirq[i] = 0;

    [self _insertResource:[[KernBusItemResource alloc]
				initWithItemCount:IO_NUM_SPARC_INTERRUPTS
				itemKind:[SPARCKernBusInterrupt class]
				owner:self]
		    withKey:IRQ_LEVELS_KEY];

    [self _insertResource:[[KernBusRangeResource alloc]
				initWithExtent:RangeMAX
				kind:[KernBusMemoryRange class]
				owner:self]
		    withKey:MEM_MAPS_KEY];

    [[self class] registerBusInstance:self name:"SPARC" busId:[self busId]];

    printf("SPARC bus support enabled\n");

    [sparcBuses addObject:self];
    walk_devs(top_devinfo, checkSharedIrqLevels, _sharedirq);

    return self;
}

- (BOOL)isIRQshared:(unsigned int)irq
{
    if (_sharedirq[irq] > 1)
	return YES;
    else
	return NO;
}

- (const char **)resourceNames
{
    return resourceNameStrings;
}

- free
{
    if ([self areResourcesActive])
	return self;

    [[self _deleteResourceWithKey:IRQ_LEVELS_KEY] free];
    [[self _deleteResourceWithKey:MEM_MAPS_KEY] free];

    return [super free];
}

+ deviceDescriptionFromConfigTable:table
{
    return [[SPARCKernDeviceDescription alloc] initFromConfigTable:table];
}

@end

/*
 * Called for the interrupt: the handlers in turn until one takes it.
 */
int
SPARCKernBusInterruptDispatch(
    void		*_interrupt,
    void		*state
)
{
    KernBusInterrupt_	*interrupt = (KernBusInterrupt_ *)_interrupt;
    id			*deviceInterrupt;
    int			deviceInterruptCount;
    int			(*handler)() = interrupt->_deviceHandler;
    int			result = 0;

    KernLockAcquire(interrupt->_interruptLock);

    deviceInterrupt = ((List *)interrupt->_attachedInterrupts)->dataPtr;
    deviceInterruptCount = interrupt->_attachedInterruptCount;

    while (deviceInterruptCount-- > 0) {
	result = (*handler)(*deviceInterrupt++, state);
	if (result)
	    break;
    }

    KernLockAcquire(interrupt->_suspendLock);
    KernLockRelease(interrupt->_suspendLock);

    KernLockRelease(interrupt->_interruptLock);

    return (result);
}
