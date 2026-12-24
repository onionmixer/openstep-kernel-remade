/*
 * SUNMouse.h (plan 1068): the SPARC form.
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "bsd/dev/sparc/SUNMouse.m", ivars and methods of its ObjC records).
 * No reference tree has this class; the form is that of PCPointer.h and is near
 * Darwin 0.1 kernel/bsd/dev/ppc/PPCMouse.h.  The notices of that Darwin 0.1
 * file follow this comment (plan 1132, D431; license judgement: D017).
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
// 	Copyright (c) 1992 NeXT Computer, Inc.  All rights reserved. 
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */

#ifdef	DRIVER_PRIVATE

#import <bsd/dev/sparc/PCPointer.h>
#import <bsd/dev/sparc/TYPE5Keyboard.h>

@interface SUNMouse : PCPointer
{
@private
    TYPE5Keyboard	*kbdDevice;
    port_set_name_t	portSet;
    int			resolution;
}

- (BOOL)mouseInit:deviceDescription;
- free;
- (int)getResolution;

@end

#endif	/* DRIVER_PRIVATE */
