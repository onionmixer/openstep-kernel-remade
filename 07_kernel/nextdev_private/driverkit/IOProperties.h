/*
 * driverkit/IOProperties.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver bus and display modules (plan 345) and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IOProperties.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef __IOPROPERTIES__
#define __IOPROPERTIES__ 1


#define IOPropMachineClass	"IOMachineClass"
#define IOPropMachineGestalt	"IOMachineGestalt"
#define IOPropSlotConfiguration	"IOSlotConfiguration"
#define IOPropDeviceClass	"IODeviceClass"
#define IOPropDeviceType	"IODeviceType"
#define IOPropDriverNames	"IODriverNames"
#define IOPropDevicePath	"IODevicePath"
#define IOPropUnit		"IOUnit"
#define IOPropConnectorName	"IOConnectorName"
#define IOPropSlotName		"IOSlotName"
#define IOPropPartitionNumber	"IOPartitionNumber"

#define IOClassSCSIController	"IOSCSIController"
#define IOClassIDEController	"IOIDEController"
#define IOClassATAPIController	"IOATAPIController"
#define IOClassBlock		"IOBlock"
#define IOClassDisk		"IODisk"
#define IOClassDiskPartition   	"IODiskPartition"
#define IOClassNetwork		"IONetwork"
#define IOClassEthernet		"IOEthernet"
#define IOClassFramebuffer	"IOFramebuffer"

#define IOTypePPC		"IOPPC"
#define IOTypePCComp		"IOPCComp"
#define IOTypePCI		"IOPCI"
#define IOTypeSCSI		"IOSCSI"
#define IOTypeIDE		"IOIDE"
#define IOTypeATAPI		"IOATAPI"
#define IOTypeFloppy		"IOFloppy"

// SCSI / ATAPI devices
#define IOTypeTape		"IOTape"
#define IOTypePrinter		"IOPrinter"
#define IOTypeWORM		"IOWorm"
#define IOTypeCDROM		"IOCDROM"
#define IOTypeScanner		"IOScanner"
#define IOTypeOptical		"IOOptical"
#define IOTypeChanger		"IOChanger"

// Connectors
#define IOConnectInternal    	"Internal"
#define IOConnectExternal    	"External"
#define IOConnectIntExt    	"Internal/External"

// Block devices
#define IOTypeRemovableDisk    	"IORemovableDisk"
#define IOTypeWriteProtectedDisk "IOWriteProtectedDisk"

// Disk Partitions
#define IOTypeUFS	    	"IOUFS"
#define IOTypeHFS	    	"IOHFS"

// IOPropSlotConfiguration: configuration
#define IO_SLOTS_UNKNOWN	0
#define IO_SLOTS_VERTICAL	1
#define IO_SLOTS_HORIZONTAL	2

// IOPropSlotConfiguration: direction
#define IO_SLOTS_TOP2BOTTOM    	0
#define IO_SLOTS_LEFT2RIGHT	0
#define IO_SLOTS_BOTTOM2TOP    	1
#define IO_SLOTS_RIGHT2LEFT	1

typedef struct {
	unsigned int	spare:16;
	unsigned int	configuration:7;
	unsigned int	direction :1;
	unsigned int	numberSlots:8;
} IOSlotConfiguration;

#endif  // __IOPROPERTIES__
