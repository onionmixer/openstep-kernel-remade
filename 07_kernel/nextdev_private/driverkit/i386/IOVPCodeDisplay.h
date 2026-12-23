/*
 * driverkit/i386/IOVPCodeDisplay.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/i386/IOVPCodeDisplay.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef IOVPCODEDISPLAY_H__
#define IOVPCODEDISPLAY_H__

#import <driverkit/IOFrameBufferDisplay.h>
#import <driverkit/i386/vpCode.h>

#define VP_VERIFY_MODE			0
#define VP_INITIALIZE_MODE		1
#define VP_ENABLE_LINEAR_FRAMEBUFFER	2
#define VP_RESET_VGA			3
#define VP_SET_DEFAULT_MODE		4
#define VP_GET_DISPLAY_INFO		5
#define VP_GET_PIXEL_ENCODING		6
#define VP_SET_TRANSFER_TABLE		7
#define VP_TRANSFER_TABLE		8

@interface IOVPCodeDisplay:IOFrameBufferDisplay
{
    /* The transfer tables for this mode. */
    unsigned char *redTransferTable;
    unsigned char *greenTransferTable;
    unsigned char *blueTransferTable;

    /* The number of entries in the transfer table. */
    int transferTableCount;

    /* The current screen brightness. */
    int brightnessLevel;
@private
    unsigned int *_vpCode;
    unsigned int _vpCodeCount;
    unsigned int _vpCodeReceived;
    unsigned long _videoRamAddress;
    unsigned long _videoRamSize;
    BOOL _debug;

    /* Reserved for future expansion. */
    int _IOVPCodeDisplay_reserved[8];
}
- initFromDeviceDescription: deviceDescription;
- (void)enterLinearMode;
- (void)revertToVGAMode;
- setBrightness:(int)level token:(int)t;
- setTransferTable:(const unsigned int *)table count:(int)count;
- getVPCodeFilename:(char *)parameterArray count:(unsigned int *)count;
- runVPCode:(unsigned int)entryPoint withRegs:(VPInstruction *)initialRegs;
@end

#endif	/* IOVPCODEDISPLAY_H__ */
