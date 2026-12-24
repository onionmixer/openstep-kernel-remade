/*
 * bsd/dev/sparc/PCPointerDefs.h - kernel-private header (plan 1065): the SPARC form of the 07 i386 header.
 *
 * Not in the OPENSTEP 4.2 SDK; needed by kernel-tree objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PCPointerDefs.h; kept as project-authored under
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

// TO DO:
//
// NOTES:
// * This module defines types and protocols for use by PCPointer clients.
//

#ifdef	DRIVER_PRIVATE

//
// The following structure defines an event on the pointer.
// We pass events of this form to the object registered as
// our event target.
//
typedef struct _t_PCPointerEvent {
    ns_time_t timeStamp;	// When did this event happen
    union {
	unsigned char buf[4];
	struct {
	    unsigned int pad:6;
	    unsigned int rightButton:1;
	    unsigned int leftButton:1;
	    int dx:8;
	    int dy:8;
	} values;
    } data;
} PCPointerEvent;


//
// The following protocol must be implemented by any class that wishes to
// receive pointer events. When such a class wishes to receive events it
// invokes the setEventTarget: method of the PCPointer instance specifying
// itself as the target. When the PCPointer instance has an event to dispatch,
// it will invoke the dispatchMouseEvent: method defined in this protocol.
//
@protocol PCPointerTarget

- (void)dispatchPointerEvent:(PCPointerEvent *)event;

@end

#endif	/* DRIVER_PRIVATE */
