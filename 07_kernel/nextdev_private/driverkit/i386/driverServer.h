/*
 * driverkit/i386/driverServer.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/i386/driverServer.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <driverkit/i386/driverTypesPrivate.h>

/*
 * EISA Specific calls.
 */
 
/* Routine IOGetEISADeviceConfig */
IOReturn _IOGetEISADeviceConfig (
	port_t device,
	IOEISAInterruptList irq_conf,
	unsigned int *irq_confCnt,
	IOEISADMAChannelList dma_conf,
	unsigned int *dma_confCnt,
	IOEISAPortMap io_conf,
	unsigned int *io_confCnt,
	IOEISAMemoryMap phys_conf,
	unsigned int *phys_confCnt);

/* Routine IOMapEISADevicePorts */
IOReturn _IOMapEISADevicePorts (
	port_t device,
	thread_t thread);

/* Routine IOUnMapEISADevicePorts */
IOReturn _IOUnMapEISADevicePorts (
	port_t device,
	thread_t thread);

/* Routine IOMapEISADeviceMemory */
IOReturn _IOMapEISADeviceMemory (
	port_t device,
	task_t target_task,
	vm_offset_t phys,
	vm_size_t length,
	vm_offset_t *addr,
	BOOL anywhere,
	IOCache cache);

/* Routine IOEnableEISAInterrupt */
IOReturn _IOEnableEISAInterrupt (
	port_t device,
	int interrupt);

/* Routine IODisableEISAInterrupt */
IOReturn _IODisableEISAInterrupt (
	port_t device,
	int interrupt);
