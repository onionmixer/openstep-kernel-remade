/*
 * bsd/dev/i386/EventSrcPCPointer.h - kernel-private header (plan 304, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/EventSrcPCPointer.h; kept as project-authored under
 * D030/D032.  The notices of that file follow this comment (plan 1131, D430;
 * license judgement: D017).
 */
/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 * 
 * "Portions Copyright (c) 1999 Apple Computer, Inc.  All Rights
 * Reserved.  This file contains Original Code and/or Modifications of
 * Original Code as defined in and that are subject to the Apple Public
 * Source License Version 1.0 (the 'License').  You may not use this file
 * except in compliance with the License.  Please obtain a copy of the
 * License at http://www.apple.com/publicsource and read it before using
 * this file.
 * 
 * The Original Code and all software distributed under the License are
 * distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License."
 * 
 * @APPLE_LICENSE_HEADER_END@
 */
/* 	Copyright (c) 1992 NeXT Computer, Inc.  All rights reserved. 
 */
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */

#ifdef	DRIVER_PRIVATE

#import <driverkit/IOEventSource.h> 
#import <driverkit/eventProtocols.h> 
#import <bsd/dev/ev_types.h>
#import <bsd/dev/i386/PCPointer.h>
#import <bsd/dev/i386/PCPointerDefs.h>

@interface EventSrcPCPointer : IOEventSource <PCPointerTarget>
{
@private
    id		deviceLock;		// Locks access to this device
    id		pointerDevice;		// Underlying PC pointer device
    ns_time_t 	lastTimestamp;		// Time of last pointer event (ns)
    unsigned	resolution;		// Pointer resolution
    int		resScaling;		// 256 * (72/resolution) - used to normalize to m68k mouse
    int		dxRemainder;		// fractional pixel movements
    int		dyRemainder;
    NXMouseButton	buttonMode;	// The "handedness" of the pointer
    NXMouseScaling	pointerScaling;	// Scaling table
    BOOL 	inverted;		// inverted directional axes
}

+ probe;		// Our factory method
- init;
- free;
- (IOReturn)getIntValues:(unsigned *)parameterArray
	forParameter:(IOParameterName)parameterName
	count:(unsigned int *)count;
- (IOReturn)setIntValues:(unsigned *)parameterArray
	forParameter:(IOParameterName)parameterName
	count:(unsigned int)count;
- (void)setResolution:(unsigned) res;
- (void)setInverted:(BOOL)flag;

@end

#endif	/* DRIVER_PRIVATE */

