/*
 * driverkit/i386/driverTypesPrivate.h - kernel-private header (plan 344, D030).
 *
 * Needed by the kernel-tree MIG server driverkit/driverServerServer.c and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/i386/driverTypesPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <driverkit/driverTypes.h>

typedef IORange		IOEISAPortRange;

#define IO_NUM_EISA_PORT_RANGES		20
typedef IOEISAPortRange	IOEISAPortMap[IO_NUM_EISA_PORT_RANGES];

typedef IORange		IOEISAMemoryRange;

#define IO_NUM_EISA_MEMORY_RANGES	9
typedef IOEISAMemoryRange	IOEISAMemoryMap[IO_NUM_EISA_MEMORY_RANGES];

typedef int	IOEISAInterrupt;

#define IO_NUM_EISA_INTERRUPTS		7
typedef IOEISAInterrupt	IOEISAInterruptList[IO_NUM_EISA_INTERRUPTS];

typedef int	IOEISADMAChannel;

#define IO_NUM_EISA_DMA_CHANNELS	4
typedef IOEISADMAChannel	IOEISADMAChannelList[IO_NUM_EISA_DMA_CHANNELS];
