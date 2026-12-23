/*
 * driverkit/SCSIDiskThread.h - driverkit private header (plan 312, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; imported by Kernel/SCSIDiskPrivate.m, whose
 * object matches the original kernel bytes.  The text is nearly the same as
 * Darwin 0.1 driverkit-1/driverkit/SCSIDiskThread.h; kept as project-authored
 * under D030, without Darwin's notices (license judgement: D017).
 */

#import <sys/types.h>
#import <driverkit/SCSIDisk.h>
#import <driverkit/SCSIDiskTypes.h>
#import <bsd/dev/scsireg.h>

@interface SCSIDisk(Thread)

- (void)doSdBuf			: (sdBuf_t *)sdBuf;
- (void)logOpInfo 		: (sdBuf_t *)sdBuf
				  sense : (esense_reply_t *)senseReply;

- (void)genRwCdb 		: (cdb_t *)cdbp
				  readFlag : (BOOL)readFlag
				  block : (u_int)block
				  blockCnt : (u_int)blockCnt;
- (sc_status_t)setupScsiReq	: (sdBuf_t *)sdBuf
				  scsiReq : (IOSCSIRequest *)scsiReq;
- (sc_status_t)reqSense 	: (esense_reply_t *)esenseReply;
- (void)sdIoComplete 		: (sdBuf_t *)sdBuf;
- (void)unlockIoQLock;

@end

extern volatile void sdIoThread(id me);

