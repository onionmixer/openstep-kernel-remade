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

/*
 * kernBootStruct.h (plans 1066, 1067).
 *
 * From Darwin 0.1 kernel/machdep/ppc/kernBootStruct.h (notice above), changed
 * as the OPENSTEP 4.2 SPARC kernel bytes require (D024): one more word stands after
 * magicCookie (name provisional).  0xd128 bytes, as in the original.
 */

#define GRAPHICS_MODE	1
#define TEXT_MODE 0

#define KERNBOOTMAGIC 0xa7a7a7a7

#define CONFIG_SIZE (12 * 4096)
#define NDRIVERS		64

typedef struct {
    char    *address;			// address where driver was loaded
    int	    size;
} driver_config_t;

typedef struct {
    short   version;
    char    bootString[160];		// string we booted with
    int	    magicCookie;		// +0xa4, KERNBOOTMAGIC if struct valid
    int	    _word0;
    int	    rootdev;			// +0xac
    int	    convmem;
    char    boot_file[128];		// name of the kernel we booted
    int	    first_addr0;
    int	    graphicsMode;		// did we boot in graphics mode?
    int	    kernDev;
    int     numBootDrivers;		// +0x140, drivers loaded by booter
    char    *configEnd;
    int	    kaddr;
    int     ksize;
    void    *rld_entry;

    driver_config_t driverConfig[NDRIVERS];	// +0x154

    char   _reserved[4052 - sizeof(driver_config_t) * NDRIVERS];

    char   config[CONFIG_SIZE];		// +0x1128, the config file contents
} KERNBOOTSTRUCT;

extern KERNBOOTSTRUCT	static_KERNBOOTSTRUCT;
#define KERNSTRUCT_ADDR	(&static_KERNBOOTSTRUCT)
