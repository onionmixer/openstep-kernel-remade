/*
 * driverkit/driverTypesPrivate.h - kernel-private header (plan 344, D030).
 *
 * Needed by the kernel-tree MIG server driverkit/driverServerServer.c and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin
 * 0.1 driverkit-1/driverkit/driverTypesPrivate.h; kept as project-authored
 * under D030.  The notices of that file follow this comment (plan 1131,
 * D430; license judgement: D017).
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

#ifndef	_DRIVERKIT_DRIVERTYPES_PRIVATE_
#define _DRIVERKIT_DRIVERTYPES_PRIVATE_

typedef port_t IODevicePort;

/*
 * Config data passsed to _IOProbeDriver().
 */
#define IO_CONFIG_TABLE_SIZE	(4 * 1024)
typedef unsigned char 	IOConfigData[IO_CONFIG_TABLE_SIZE];

/*
 * Pull in machine specific stuff.
 */

#import <driverkit/machine/driverTypesPrivate.h>

#endif	_DRIVERKIT_DRIVERTYPES_PRIVATE_
