/*
 * bsd/dev/i386/kbd_entries.h - kernel-private header (plan 327, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/kmDevice.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin
 * 0.1 kernel/bsd/dev/i386/kbd_entries.h; kept as project-authored under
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
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */

#ifdef	KERNEL_PRIVATE

#import	<bsd/dev/evsio.h>
#import <driverkit/IOEventSource.h>
#import	<bsd/dev/i386/PCKeyboardDefs.h>

struct keyboard_entries {
    int (*keyboard_reboot)();
    int (*steal_keyboard_event)();
};

void keyboard_reboot(void);
PCKeyboardEvent *steal_keyboard_event(void);
void register_keyboard_entries(struct keyboard_entries *list);

#endif	/* KERNEL_PRIVATE */
