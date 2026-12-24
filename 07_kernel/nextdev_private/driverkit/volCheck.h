/*
 * driverkit/volCheck.h - driverkit private header (plan 317, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by volCheck.m, whose object matches
 * the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/volCheck.h; kept as project-authored under D030.
 * The notices of that file follow this comment (plan 1131, D430; license
 * judgement: D017).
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
/* 	Copyright (c) 1991 NeXT Computer, Inc.  All rights reserved. 
 */
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */

 
#import <driverkit/IODisk.h>
#import <kernserv/insertmsg.h>

/*
 * One-time only initialization.
 */
void volCheckInit();

/*
 * Register a removable media drive.
 */
void volCheckRegister(id diskObj,
	dev_t blockDev,
	dev_t rawDev);
	
/*
 * Unregister a removable media drive. This probably should never happen,
 * at least not in the kernel...
 */
void volCheckUnregister(id diskObj);

/*
 * Request a "please insert disk" panel.
 */
void volCheckRequest(id diskObj,		// requestor
	int diskType);				// PR_DRIVE_FLOPPY, etc.
	

/*
 * Notify volCheck thread that specified device is in a "disk ejecting" state.
 */
void volCheckEjecting(id diskObj,
	int diskType);				// PR_DRIVE_FLOPPY, etc.

/*
 * Notify volCheck that disk has gone not ready. Typically called on
 * gross error detection.
 */
void volCheckNotReady(id diskObj);

/*
 * Some #defines from voldev.h and insertmsg.h, files which we can't import
 * in user mode...
 */

/*
 * p2 values for PR_PT_DISK_NUM / PR_PT_DISK_LABEL
 */
#define PR_DRIVE_FLOPPY         0       	/* floppy disk */
#define PR_DRIVE_OPTICAL        1       	/* OMD-1 (5.25") optical */
#define PR_DRIVE_SCSI           2       	/* removable SCSI disk */

