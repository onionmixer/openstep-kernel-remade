/*
 * driverkit/IOEthernetPrivate.h - driverkit private header (plan 310, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by Kernel/IOEthernetDebugger.m, whose
 * object matches the original kernel bytes.  The text is nearly the same as
 * Darwin 0.1 driverkit-1/driverkit/IOEthernetPrivate.h; kept as
 * project-authored under D030, without Darwin's notices (license judgement: D017).
 */

#ifdef	KERNEL

#import <driverkit/IOEthernet.h>

#ifndef sparc
void reserveDebuggerLock(id debuggerDeviceObject);
void releaseDebuggerLock(id debuggerDeviceObject);
#endif 

#if sparc
void
    en_reset(BOOL enable);
#endif sparc
/*
 * A linked list of these structs is kept in _multicastQueue. Each 
 * represents one "legal" multicast address to which we will respond. 
 */
typedef struct {
	enet_addr_t	address;
	queue_chain_t	link;
	int		refCount;
} enetMulti_t;
		
@interface IOEthernet(EthernetDebugger)

- (void)registerAsDebuggerDevice;
#ifndef sparc
- (void)reserveDebuggerLock;
- (void)releaseDebuggerLock;
#endif

@end

@interface IOEthernet(PrivateMethods)

- (queue_head_t *)multicastQueue;
- (void)enableMulticast:(enet_addr_t *)addrs;
- (void)disableMulticast:(enet_addr_t *)addrs;
- (void)enqueueMulticast:(enet_addr_t *)addrs;
- (void)dequeueMulticast:(enet_addr_t *)addrs;
- (enetMulti_t *)searchMulti:(enet_addr_t *)addrs;

@end

#endif
