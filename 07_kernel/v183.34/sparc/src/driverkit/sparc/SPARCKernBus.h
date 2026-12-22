/*
 * SPARCKernBus.h (plan 1066).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel's ObjC records
 * (D024).  The text is nearly the same as Darwin 0.1
 * kernel/driverkit/ppc/PPCKernBus.h; kept as project-authored under
 * D027/D030, without Darwin's notices (license judgement: D017).
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/KernBus.h>
#import <driverkit/KernBusMemory.h>
#import <driverkit/KernBusInterrupt.h>
#import <driverkit/sparc/driverTypesPrivate.h>

@interface SPARCKernBusInterrupt : KernBusInterrupt <KernBusInterrupt>
{
@private
    id		_SPARCLock;
    int		_priorityLevel;
    BOOL	_irqAttached;
    BOOL	_irqEnabled;
}

@end

#define IO_PORTS_KEY 		"I/O Ports"
#define MEM_MAPS_KEY 		"Memory Maps"
#define IRQ_LEVELS_KEY		"IRQ Levels"
#define DMA_CHANNELS_KEY	"DMA Channels"

@interface SPARCKernBus : KernBus
{
@private
    unsigned char	_sharedirq[IO_NUM_SPARC_INTERRUPTS];
}

+ (BOOL)isIRQshared:(unsigned int)irq;

- init;
- (BOOL)isIRQshared:(unsigned int)irq;
- free;

@end

#endif	/* DRIVER_PRIVATE */
