/*
 * SPARCFrameBufferDisplay.m (plan 1068).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "sparc/SPARCFrameBufferDisplay.m", 0xf00e6a34-0xf00ea1dc).
 * The text is nearly the same as Darwin 0.1
 * driverkit-1/libDriver/Kernel/IOFrameBufferDisplay.m; kept as
 * project-authored under D027/D030.  The notices of that file follow this
 * comment (plan 1126, D425; license judgement: D017).
 */
/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 * 
 * Portions Copyright (c) 1999 Apple Computer, Inc.  All Rights
 * Reserved.  This file contains Original Code and/or Modifications of
 * Original Code as defined in and that are subject to the Apple Public
 * Source License Version 1.1 (the "License").  You may not use this file
 * except in compliance with the License.  Please obtain a copy of the
 * License at http://www.apple.com/publicsource and read it before using
 * this file.
 * 
 * The Original Code and all software distributed under the License are
 * distributed on an "AS IS" basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON- INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License.
 * 
 * @APPLE_LICENSE_HEADER_END@
 */
/* 	Copyright (c) 1992-96 NeXT Software, Inc.  All rights reserved. 
 */
/* Modified 2026-12-23: see 07_kernel/MODIFICATIONS.md */

#define KERNEL_PRIVATE 1
#define DRIVER_PRIVATE 1

/* Notes:
 *   The definition of a standard frame buffer is anything with direct
 *   32 bit access to a 2 & 8 bit gray, 8 & 16 & 32 bit color. For 16 bit
 *   displays we support both 4/4/4 and 5/5/5 samples per channel. 
 *
 *   This class implements the evScreen protocol for all StdFBDisplays. Well,
 *   almost. The setBrightness method doesn't do anything. Subclasses must
 *   override this and implement it as appropriate for the device.
 *
 *   To find things that need to be fixed, search for FIX, to find questions
 *   to be resolved, search for ASK, to find stuff that still needs to be
 *   done, search for TO DO.
 */

#import <string.h>
#import <stdlib.h>
#import	<driverkit/EventDriver.h>
#import	<bsd/dev/evio.h>

#import <driverkit/IODisplayPrivate.h>
#import	<driverkit/IOFrameBufferDisplay.h>
#import	<driverkit/IOFrameBufferShared.h>
#import <driverkit/IODirectDevicePrivate.h>
#import <driverkit/displayDefs.h>
#import <driverkit/sparc/directDevice.h>
#import <driverkit/sparc/driverTypes.h>

#define CLEARSEMA(shmem)	ev_unlock(&shmem->cursorSema)
#define SETSEMA(shmem)		\
	if (!ev_try_lock(&shmem->cursorSema)) return self;
#define TOUCHBOUNDS(one, two) \
	(((one.minx < two.maxx) && (two.minx < one.maxx)) && \
	((one.miny < two.maxy) && (two.miny < one.maxy)))

#define	GetShmem(instance)	((StdFBShmem_t *)(instance->priv))

@implementation IOFrameBufferDisplay

//
// BEGIN:	Generic utility routines and methods
//
- (IOReturn)_registerWithED
// Description:	Register this display device with the event driver.
{
    int token;
    int shmem_size;
    Bounds bounds;
    StdFBShmem_t *shmem;
    
    token = [[EventDriver instance] registerScreen:self
	bounds:&bounds
	shmem:&(self->priv)
	size:&shmem_size];
    if ( token == -1 )
	return IO_R_INVALID_ARG;
    // We allow the shmem_size to be less than sizeof(StdFBShmem_t)
    // so that we need not consume the extra space that some of the
    // larger cursor variants require if we are really a lower bitdepth.
    if ( shmem_size > sizeof(StdFBShmem_t) )
    {
	IOLog("%s: shmem_size > sizeof (StdFBShmem_t)(%d<>%d)\n",
	    [self name], shmem_size, sizeof (StdFBShmem_t));
	[[EventDriver instance]	unregisterScreen:token];
	return IO_R_INVALID_ARG;
    }
    shmem = GetShmem(self);
    // Init shared memory area
    memset((char *)shmem, 0, shmem_size);
    shmem->cursorShow = 1;
    shmem->screenBounds = bounds;
    [self setToken:token];
    
    return IO_R_SUCCESS;
}

static inline unsigned int MUL32(unsigned int a, unsigned int b)
{
    unsigned int v, w;

    v  = ((a & 0xff00ff00) >> 8) * b;
    v += ((v & 0xff00ff00) >> 8) + 0x00010001;
    w  = (a & 0x00ff00ff) * b;
    w += ((w & 0xff00ff00) >> 8) + 0x00010001;

    return (v & 0xff00ff00) | ((w >> 8) & 0x00ff00ff);
}

static void StdFBDisplayCursor8(IOFrameBufferDisplay *inst)
// Description: Displays the cursor on the framebuffer by first saving
//		what's underneath the cursor, then drawing the cursor there.
//		NOTE:The topleft of the cursorRect passed in is not
//		necessarily the cursor location.The cursorRect is adjusted to
//		compensate for the cursor hotspot.If the frame buffer is
//		cacheable, flush at the end of the drawing operation. A
//		saveRect is stored which defines the actual area of the screen
//		that is saved.This is used by RemoveCursor in restoring the
//		screen data later.
{
    IODisplayInfo *dpy;
    StdFBShmem_t *shmem;
    vm_offset_t startPtr;		/* Starting screen data pointer */
    unsigned int vramRow;
    Bounds saveRect;
    int i, j, width, height, cursRow;
    unsigned char *vramPtr;	/* screen data pointer */
    unsigned char *savePtr;	/* saved screen data pointer */
    unsigned short s, d;
    unsigned char dst, alpha;
    unsigned int rgb32val;
    volatile unsigned char *cursPtr;
    volatile unsigned char *maskPtr;		/* cursor mask pointer */
    unsigned int *_bm256To38SampleTable;
    unsigned char *_bm38To256SampleTable;

    dpy = [inst displayInfo];
    shmem = GetShmem(inst);
    saveRect = shmem->cursorRect;
    /* Clip saveRect vertical within screen bounds */
    if (saveRect.miny < shmem->screenBounds.miny)
	saveRect.miny = shmem->screenBounds.miny;
    if (saveRect.maxy > shmem->screenBounds.maxy)
	saveRect.maxy = shmem->screenBounds.maxy;
    if (saveRect.minx < shmem->screenBounds.minx)
	saveRect.minx = shmem->screenBounds.minx;
    if (saveRect.maxx > shmem->screenBounds.maxx)
	saveRect.maxx = shmem->screenBounds.maxx;
    shmem->saveRect = saveRect; /* Remember save rect for RemoveCursor */

    vramRow = dpy->totalWidth;	/* Scanline width in pixels */
    vramPtr = (unsigned char *)dpy->frameBuffer + 
        (vramRow * (saveRect.miny - shmem->screenBounds.miny)) +
	(saveRect.minx - shmem->screenBounds.minx);
    startPtr = (vm_offset_t) vramPtr;
    width = saveRect.maxx - saveRect.minx;
    height = saveRect.maxy - saveRect.miny;
    vramRow -= width;
    
    cursRow = CURSORWIDTH - width;
    savePtr = shmem->cursor.bw8.save;
    cursPtr = shmem->cursor.bw8.image[shmem->frame];
    maskPtr = shmem->cursor.bw8.mask[shmem->frame];
    i = (saveRect.miny - shmem->cursorRect.miny) * CURSORWIDTH +
	(saveRect.minx - shmem->cursorRect.minx);
    cursPtr += i;
    maskPtr += i;

    if (dpy->colorSpace == IO_OneIsWhiteColorSpace) {
	for (i = height; --i>=0; ) {
	    for (j = width; --j>=0; ) {
		int t;
		d = *savePtr++ = *vramPtr;
		s = *cursPtr++;
		t = d * (255 - *maskPtr++);
		d = s + ((t + (t >> 8) + 1) >> 8);
		*vramPtr++ = d;
	    }
	    cursPtr += cursRow; /* starting point of next cursor line */
	    maskPtr += cursRow;
	    vramPtr += vramRow; /* starting point of next screen line */
	}
    } else { // dpy->colorSpace == IO_RGBColorSpace 
	_bm256To38SampleTable = inst->_bm256To38SampleTable;
	_bm38To256SampleTable = inst->_bm38To256SampleTable;
	for (i = height; --i>=0; ) {
	    for (j = width; --j>=0; savePtr++,maskPtr++,cursPtr++,vramPtr++) {
		*savePtr = *vramPtr;
		if (alpha = *maskPtr) {
		    dst = *cursPtr;
		    if (alpha = ~alpha) {
			rgb32val = _bm256To38SampleTable[*vramPtr];
			rgb32val = (_bm256To38SampleTable[dst] & ~0xff) +
				   MUL32(rgb32val, alpha);
			if ((rgb32val ^ (rgb32val>>8)) & 0x00ffff00)
			    dst = _bm38To256SampleTable[(rgb32val>>24)        + 0] +
				  _bm38To256SampleTable[((rgb32val>>16)&0xff) + 256] +
				  _bm38To256SampleTable[((rgb32val>>8)&0xff)  + 512];
			else
			    dst = _bm38To256SampleTable[(rgb32val>>24)    + 768];
		    }
		    *vramPtr = dst;
		}
	    }
	    cursPtr += cursRow; /* starting point of next cursor line */
	    maskPtr += cursRow;
	    vramPtr += vramRow; /* starting point of next screen line */
	}
    }
}

static void StdFBRemoveCursor8(IOFrameBufferDisplay *inst)
// Description:	RemoveCursor erases the cursor by replacing the background
//		image that was saved by the previous call to DisplayCursor.
//		If the frame buffer is cacheable, flush at the end of the
//		drawing operation.
{
    IODisplayInfo *dpy;
    StdFBShmem_t *shmem;
    short i, j, width;
    vm_offset_t startPtr;
    unsigned int vramRow;
    Bounds saveRect;
    unsigned char *vramPtr;
    unsigned char *savePtr;

    dpy = [inst displayInfo];
    shmem = GetShmem(inst);
    saveRect = shmem->saveRect;
    vramRow = dpy->totalWidth;	/* Scanline width in pixels */
    vramPtr = (unsigned char *)dpy->frameBuffer +
        (vramRow * (saveRect.miny - shmem->screenBounds.miny))
	+ (saveRect.minx - shmem->screenBounds.minx);
    width = saveRect.maxx - saveRect.minx;
    vramRow -= width;
    savePtr = shmem->cursor.bw8.save;
    startPtr = (vm_offset_t) vramPtr;
    for (i = saveRect.maxy - saveRect.miny; --i != -1; ) {
	for (j = width; --j != -1; )
	    *vramPtr++ = *savePtr++;
	vramPtr += vramRow;
    }
}

static void StdFBDisplayCursor32(IOFrameBufferDisplay *inst)
{
    IODisplayInfo *dpy;
    StdFBShmem_t *shmem;
    unsigned int vramRow;
    Bounds saveRect;
    int i, j, width, cursRow;
    unsigned int *vramPtr;	/* screen data pointer */
    unsigned int *savePtr;	/* saved screen data pointer */
    unsigned int s, d, f;
    volatile unsigned int *cursPtr;

    dpy = [inst displayInfo];
    shmem = GetShmem(inst);
    saveRect = shmem->cursorRect;
    /* Clip saveRect vertical within screen bounds */
    if (saveRect.miny < shmem->screenBounds.miny)
	saveRect.miny = shmem->screenBounds.miny;
    if (saveRect.maxy > shmem->screenBounds.maxy)
	saveRect.maxy = shmem->screenBounds.maxy;
    if (saveRect.minx < shmem->screenBounds.minx)
	saveRect.minx = shmem->screenBounds.minx;
    if (saveRect.maxx > shmem->screenBounds.maxx)
	saveRect.maxx = shmem->screenBounds.maxx;
    shmem->saveRect = saveRect; /* Remember save rect for RemoveCursor */

    vramRow = dpy->totalWidth;	/* Scanline width in pixels */
    vramPtr = (unsigned int *)dpy->frameBuffer + 
        (vramRow * (saveRect.miny - shmem->screenBounds.miny)) +
	(saveRect.minx - shmem->screenBounds.minx);
    width = saveRect.maxx - saveRect.minx;
    vramRow -= width;
    
    cursRow = CURSORWIDTH - width;
    savePtr = shmem->cursor.rgb24.save;
    cursPtr = shmem->cursor.rgb24.image[shmem->frame];
    cursPtr += (saveRect.miny - shmem->cursorRect.miny) * CURSORWIDTH +
		(saveRect.minx - shmem->cursorRect.minx);

    if (dpy->pixelEncoding[0] == IO_SampleTypeAlpha ||
	dpy->pixelEncoding[0] == IO_SampleTypeSkip) {
	/* Pixel format is Axxx */
	for (i = saveRect.maxy - saveRect.miny; --i != -1; ) {
	    for (j = width; --j != -1; ) {
		d = *savePtr++ = *vramPtr;
		s = *cursPtr++;
		f = s >> 24;
		if (f) {
		    if (f == 0xff)		// Opaque pixel
			*vramPtr++ = s;
		    else {			// SOVER the cursor pixel
			s <<= 8;  d <<= 8;   /* Now pixels are xxxA */
			f ^= 0xFF;
			d = s+(((((d&0xFF00FF00)>>8)*f+0x00FF00FF)&0xFF00FF00)
			    | ((((d & 0x00FF00FF)*f+0x00FF00FF)>>8) &
				0x00FF00FF));
			*vramPtr++ = (d>>8) | 0xff000000;
		    }
		} else			// Transparent cursor pixel
		    vramPtr++;
	    }
	    cursPtr += cursRow; /* starting point of next cursor line */
	    vramPtr += vramRow; /* starting point of next screen line */
	}
    } else {
	/* Pixel format is xxxA */
	for (i = saveRect.maxy - saveRect.miny; --i != -1; ) {
	    for (j = width; --j != -1; ) {
		d = *savePtr++ = *vramPtr;
		s = *cursPtr++;
		f = s & (unsigned int)0xFF;
		if (f) {
		    if (f == 0xff)		// Opaque pixel
			*vramPtr++ = s;
		    else {			// SOVER the cursor pixel
			f ^= 0xFF;
			d = s+(((((d&0xFF00FF00)>>8)*f+0x00FF00FF)&0xFF00FF00)
			    | ((((d & 0x00FF00FF)*f+0x00FF00FF)>>8) &
				0x00FF00FF));
			*vramPtr++ = d;
		    }
		} else			// Transparent cursor pixel
		    vramPtr++;
	    }
	    cursPtr += cursRow; /* starting point of next cursor line */
	    vramPtr += vramRow; /* starting point of next screen line */
	}
    }
}

static void StdFBRemoveCursor32(IOFrameBufferDisplay *inst)
{
    IODisplayInfo *dpy;
    StdFBShmem_t *shmem;
    int i, j, width;
    unsigned int vramRow;
    Bounds saveRect;
    unsigned int *vramPtr;
    unsigned int *savePtr;

    dpy = [inst displayInfo];
    shmem = GetShmem(inst);
    saveRect = shmem->saveRect;
    vramRow = dpy->totalWidth;	/* Scanline width in pixels */
    vramPtr = (unsigned int *)dpy->frameBuffer +
        (vramRow * (saveRect.miny - shmem->screenBounds.miny))
	+ (saveRect.minx - shmem->screenBounds.minx);
    width = saveRect.maxx - saveRect.minx;
    vramRow -= width;
    savePtr = (unsigned int *)shmem->cursor.rgb24.save;
    for (i = saveRect.maxy - saveRect.miny; --i != -1; ) {
	for (j = width; --j != -1; )
	    *vramPtr++ = *savePtr++;
	vramPtr += vramRow;
    }
}

static inline void StdFBDisplayCursor(IOFrameBufferDisplay *inst) 
{
    switch ([inst displayInfo]->bitsPerPixel) {
	case IO_8BitsPerPixel:
	    StdFBDisplayCursor8(inst);
	    break;
	case IO_24BitsPerPixel:
	    StdFBDisplayCursor32(inst);
	    break;
	case IO_12BitsPerPixel:
	case IO_15BitsPerPixel:
	default:
	    break;
    }
}

static inline void StdFBRemoveCursor(IOFrameBufferDisplay *inst) 
{
    switch ([inst displayInfo]->bitsPerPixel) {
	case IO_8BitsPerPixel:
	    StdFBRemoveCursor8(inst);
	    break;
	case IO_24BitsPerPixel:
	    StdFBRemoveCursor32(inst);
	    break;
	case IO_12BitsPerPixel:
	case IO_15BitsPerPixel:
	default:
	    break;
    }
}


#define RemoveCursor(inst)	StdFBRemoveCursor(inst)
static inline void DisplayCursor(IOFrameBufferDisplay *inst)
{
    Point hs;
    StdFBShmem_t *shmem;

    shmem = GetShmem(inst);
    hs = shmem->hotSpot[shmem->frame];
    shmem->cursorRect.maxx =
        (shmem->cursorRect.minx = (shmem->cursorLoc).x - hs.x) + 16;
    shmem->cursorRect.maxy =
        (shmem->cursorRect.miny = (shmem->cursorLoc).y - hs.y) + 16;
    StdFBDisplayCursor(inst);
    shmem->oldCursorRect = shmem->cursorRect;
}

static inline void SysHideCursor(IOFrameBufferDisplay *inst)
{
    if (!GetShmem(inst)->cursorShow++)
	RemoveCursor(inst);
}

static inline void SysShowCursor(IOFrameBufferDisplay *inst)
{
    if (GetShmem(inst)->cursorShow)
	if (!--(GetShmem(inst)->cursorShow))
	    DisplayCursor(inst);
}

static inline void CheckShield(IOFrameBufferDisplay *inst)
{
    Point hs;
    int intersect;
    Bounds tempRect;
    StdFBShmem_t *shmem;
    
    shmem = GetShmem(inst);
    /* Calculate temp cursorRect */
    hs = shmem->hotSpot[shmem->frame];
    tempRect.maxx = (tempRect.minx = (shmem->cursorLoc).x - hs.x) + 16;
    tempRect.maxy = (tempRect.miny = (shmem->cursorLoc).y - hs.y) + 16;

    intersect = TOUCHBOUNDS(tempRect, shmem->shieldRect);
    if (intersect != shmem->shielded)
	(shmem->shielded = intersect) ?
	    SysHideCursor(inst) : SysShowCursor(inst);
}
//
// END:		Generic utility routines
//


//
// BEGIN:	Implementation of the evScreen protocol
//
- hideCursor: (int)token
{
    SETSEMA(GetShmem(self));
    SysHideCursor(self);
    CLEARSEMA(GetShmem(self));
    return self;
}

- moveCursor:(Point*)cursorLoc frame:(int)frame token:(int)t
{
    StdFBShmem_t *shmem;
    
    shmem = GetShmem(self);
    SETSEMA(shmem);
    shmem->frame = frame;
    shmem->cursorLoc = *cursorLoc;
    if (!shmem->cursorShow++)
	RemoveCursor(self);
    if (shmem->cursorObscured) {
	shmem->cursorObscured = 0;
	if (shmem->cursorShow)
	    --shmem->cursorShow;
    }
    if (shmem->shieldFlag) CheckShield(self);
    if (shmem->cursorShow)
	if (!--shmem->cursorShow)
	    DisplayCursor(self);
    CLEARSEMA(shmem);
    return self;
}

- showCursor:(Point*)cursorLoc frame:(int)frame token:(int)t
{
    StdFBShmem_t *shmem;
    
    shmem = GetShmem(self);
    SETSEMA(GetShmem(self));
    shmem->frame = frame;
    shmem->cursorLoc = *cursorLoc;
    if (shmem->shieldFlag) CheckShield(self);
    SysShowCursor(self);
    CLEARSEMA(shmem);
    return self;
}

- setBrightness:(int)level token:(int)t
{
    if ( level < EV_SCREEN_MIN_BRIGHTNESS
	|| level > EV_SCREEN_MAX_BRIGHTNESS )
    {
	IOLog("%s: Invalid arg to setBrightness:%d\n",
	    [self name], level );
    }
    return self;
}
//
// END:		Implementation of the evScreen protocol
//
//
// BEGIN:	EXPORTED Methods
//
+ (BOOL)probe:deviceDescription
{
    IOFrameBufferDisplay *inst;
    
    // Create an instance and initialize some basic instance variables.
    inst = [[self alloc] initFromDeviceDescription:deviceDescription];
    if (inst == nil)
        return NO;

    [inst setDeviceKind:"Linear Framebuffer"];

    [inst registerDevice];

    return YES;
}

- initFromDeviceDescription:deviceDescription
{
    extern int sprintf(char *s, const char *format, ...);
    static int nextUnit = 0;
    char nameBuf[20];

    if ([super initFromDeviceDescription:deviceDescription] == nil)
	return [super free];

    sprintf(nameBuf, "Display%d", nextUnit);
    [self setUnit: nextUnit++];
    [self setName:nameBuf];
    return self;
}

- (IOConsoleInfo *)allocateConsoleInfo;
// Description:	Allocates a console support info structure based on this
//		display. This structure, and the functions in it, are used
//		to display alert and console windows.
{
}

static const char *
find_parameter(const char *parameter, const char *string)
{
    int c;
    size_t length;

    length = strlen(parameter);
    while (*string != 0) {
	if (strncmp(string, parameter, length) == 0) {
	    string += length;
	    while ((c = *string) != '\0' && (c == ' ' || c == '\t'))
		string++;
	    return (c != 0) ? string : 0;
	}
	string++;
    }
    return 0;
}


// Description:	Get parameters for the display object. These include support
//		for getting the frame buffer parameters, registering it
//		with the event system, returning the registration token.

- (IOReturn)getIntValues:(unsigned *)parameterArray
		forParameter:(IOParameterName)parameterName
    		count:(unsigned int *)count
{
    unsigned int fb_dimensions[STDFB_FB_DIMENSIONS_SIZE];
    IOReturn r;
    int i;
    unsigned *returnedCount = count;
    unsigned maxCount = *count;
        
    if (strcmp(parameterName, STDFB_FB_MAP) == 0) {
        parameterArray[0] = 0;
	[self enterLinearMode];
	*returnedCount = 1;
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, STDFB_FB_DIMENSIONS) == 0) {
        IODisplayInfo *display = [self displayInfo];
	
	fb_dimensions[STDFB_FB_WIDTH] = display->width;
	fb_dimensions[STDFB_FB_HEIGHT] = display->height;
	fb_dimensions[STDFB_FB_ROWBYTES] = display->rowBytes;
	fb_dimensions[STDFB_FB_FLAGS] = display->flags;
	switch (display->bitsPerPixel) {
	    case IO_2BitsPerPixel:
	        fb_dimensions[STDFB_FB_BITS_PER_PIXEL] = 2; break;
	    case IO_8BitsPerPixel:
	        fb_dimensions[STDFB_FB_BITS_PER_PIXEL] = 8; break;
	    case IO_12BitsPerPixel:
	        fb_dimensions[STDFB_FB_BITS_PER_PIXEL] = 12; break;
	    case IO_15BitsPerPixel:
	        fb_dimensions[STDFB_FB_BITS_PER_PIXEL] = 15; break;
	    case IO_24BitsPerPixel:
	        fb_dimensions[STDFB_FB_BITS_PER_PIXEL] = 32; break;
	    default:
		/* Should return an error. */
		break;
	}

	*returnedCount = 0;
	for( i=0; i<STDFB_FB_DIMENSIONS_SIZE; i++) {
	    if (*returnedCount == maxCount)
		break;
	    parameterArray[i] = fb_dimensions[i];
	    (*returnedCount)++;
	}
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, STDFB_FB_REGISTER) == 0) {
	r = [self _registerWithED];
	*returnedCount = 0;
	if (maxCount > 0) {
	    *returnedCount = 1;
	    parameterArray[0] = [self token];
	}
	return r;

    } else if (strcmp(parameterName, IO_GET_DISPLAY_INFO) == 0) {
	const IODisplayInfo *displayInfo;
	if (*count != 5)
	    return IO_R_INVALID_ARG;
	displayInfo = [self displayInfo];
	parameterArray[0] = displayInfo->width;
	parameterArray[1] = displayInfo->height;
	parameterArray[2] = displayInfo->refreshRate;
	parameterArray[3] = (unsigned)displayInfo->bitsPerPixel;
	parameterArray[4] = (unsigned)displayInfo->colorSpace;
	return IO_R_SUCCESS;

    } else {
	return [super getIntValues:parameterArray
	    forParameter:parameterName
	    count:count];
    }
}


/* Set parameters for the display object. This can be used to unregister the
 * frame buffer as well as to set the transfer function.
 */
- (IOReturn)setIntValues:(unsigned *)parameterArray
		forParameter:(IOParameterName)parameterName
    		count:(unsigned int)count
{
    int i;

    if (strcmp(parameterName, STDFB_FB_UNMAP) == 0) {
        [self revertToVGAMode];
	//[self unMapFrameBuffer];
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, STDFB_FB_UNREGISTER) == 0) {
	if (count != 1)
	    return IO_R_INVALID_ARG;
	[[EventDriver instance]	unregisterScreen:parameterArray[0]];
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, IO_SET_TRANSFER_TABLE) == 0) {
	switch ([self displayInfo]->bitsPerPixel) {
	case IO_2BitsPerPixel:
	    if (count != IO_2BPP_TRANSFER_TABLE_SIZE)
		return IO_R_INVALID_ARG;
	    break;
	case IO_8BitsPerPixel:
	    if (count != IO_8BPP_TRANSFER_TABLE_SIZE)
		return IO_R_INVALID_ARG;
	    break;
	case IO_12BitsPerPixel:
	    if (count != IO_12BPP_TRANSFER_TABLE_SIZE)
		return IO_R_INVALID_ARG;
	    break;
	case IO_15BitsPerPixel:
	    if (count != IO_15BPP_TRANSFER_TABLE_SIZE)
		return IO_R_INVALID_ARG;
	    break;
	case IO_24BitsPerPixel:
	    if (count != IO_24BPP_TRANSFER_TABLE_SIZE)
		return IO_R_INVALID_ARG;
	    break;
	default:
	    return IO_R_INVALID_ARG;
	}
	[self setTransferTable:parameterArray count:count];
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, STDFB_BM256_TO_BM38_MAP) == 0) {
	if (count != STDFB_BM256_TO_BM38_MAP_SIZE)
	    return IO_R_INVALID_ARG;
	if (_bm256To38SampleTable == NULL)
	    _bm256To38SampleTable = (unsigned int *)
			IOMalloc(STDFB_BM256_TO_BM38_MAP_SIZE * sizeof(int));
	for (i = 0; i < count; i++)
	    _bm256To38SampleTable[i] = parameterArray[i];
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, STDFB_BM38_TO_BM256_MAP) == 0) {

	if (count != STDFB_BM38_TO_BM256_MAP_SIZE)
	    return IO_R_INVALID_ARG;
	if (_bm38To256SampleTable == NULL)
	    _bm38To256SampleTable = (unsigned char *)
			IOMalloc(STDFB_BM38_TO_BM256_MAP_SIZE * sizeof(int));
	for (i = 0; i < count; i++)
	    *(((unsigned int *)_bm38To256SampleTable) + i) = parameterArray[i];
	return IO_R_SUCCESS;
    } else if (strcmp(parameterName, "SPARCFBConfigure") == 0) {
	return IO_R_SUCCESS;

    } else if (strcmp(parameterName, "IODisplayDoBlit") == 0) {
	return IO_R_RESOURCE;

    } else {
	return [super setIntValues:parameterArray forParameter:parameterName
	    count:count];
    }
}

/* Get parameters for the display object.
 */
- (IOReturn)getCharValues:(unsigned char *)parameterArray
	forParameter:(IOParameterName)parameterName
	count:(unsigned *)count
{    
    if (strcmp(parameterName, STDFB_FB_PIXEL_ENCODING) == 0) {
	if (*count != STDFB_FB_PIXEL_ENCODING_SIZE)
	    return IO_R_INVALID_ARG;

	/* Copy the format string out of the display structure */
	strncpy(parameterArray, [self displayInfo]->pixelEncoding,
		STDFB_FB_PIXEL_ENCODING_SIZE);
	return IO_R_SUCCESS;
    } else {
	return [super getCharValues:parameterArray
	    forParameter:parameterName
	    count:count];
    }
}

- (IOReturn)setCharValues:(unsigned char *)parameterArray
		forParameter:(IOParameterName)parameterName
		count:(unsigned int)count
{
    return [super setCharValues:parameterArray
	    forParameter:parameterName
	    count:count];
}

- (void)enterLinearMode;
// Description:	Put the display into linear framebuffer mode. This typically
//		happens when the window server starts running. This method
//		is implemented by subclasses in a device specific way. The
//		value returned is a pointer to the framebuffer in user space.
{
}

- (void)revertToVGAMode;
// Description:	Get the device out of whatever advanced linear mode it was
//		using and back into a state where it can be used as a standard
//		VGA device. This method is implemented by subclasses in a
//		device specific way.
{
}

- (vm_address_t)mapFrameBufferAtPhysicalAddress:(unsigned int)addr
	length:(int)length;
// Description:	Look up the physical memory location for this device instance
//		and map it into VM for use by the device driver. If problems
//		occur, the method returns (vm_address_t)0. If addr is not 0,
//		then it is used as the physical memory address and
//		length is used as the length.
{
    return (vm_address_t)0;
}

- (int)validMode:(const char *)displayMode
{
    IODisplayInfo *display;
    const char *s;

    display = [self displayInfo];
    s = find_parameter("ColorSpace:", displayMode);
    if (s == 0)
	return 0;
    if (strncmp(s, "BW:8", 4) == 0)
	return 8;
    else if (strncmp(s, "RGB:256/8", 9) == 0)
	return 256;
    else if (strncmp(s, "RGB:888/24", 9) == 0 ||
	     strncmp(s, "RGB:888/32", 9) == 0)
	return 888;
    return 0;
}

- (int)selectMode:(const IODisplayInfo *)modeList count:(int)count
	valid:(const BOOL *)isValid
{
    const char *displayMode;
    IOConfigTable *configTable;

    configTable = [[self deviceDescription] configTable];
    if (configTable == nil)
	return 0;
    displayMode = [configTable valueForStringKey:"Display Mode"];
    if (displayMode == 0)
	return 0;
    return [self validMode:displayMode];
}

- (int)selectMode: (const IODisplayInfo *)modeList count:(int)count
{
    return [self selectMode:modeList count:count valid:0];
}

- setTransferTable:(const unsigned int *)table count:(int)count
{
    return self;
}

@end
