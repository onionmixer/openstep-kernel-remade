/*
 * bsd/dev/i386/kmFontPriv.h - kernel-private header (plan 336, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/kmGraphics.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin
 * 0.1 kernel/bsd/dev/i386/kmFontPriv.h; kept as project-authored under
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

#ifdef KERNEL_PRIVATE

typedef struct {
	short width;
	short height;
	short xoff;
	short yoff;
} bbox_t;

typedef struct {
	bbox_t bbx;
	short dwidth;
	int bitx;
} bitmap_t;

#define	FONTNAMELEN		128
#define	ENCODEBASE		0x20
#define	ENCODELAST		0x7F

typedef struct {
	char font[FONTNAMELEN+1];
	unsigned short size;
	bbox_t bbx;
	bitmap_t bitmaps[ENCODELAST - ENCODEBASE + 1];
	const unsigned char bits[0];
} font_t;

/*
 * For 'c' output.
 */
typedef struct {
	char *font;
	unsigned short size;
	bbox_t bbx;
	bitmap_t bitmaps[ENCODELAST - ENCODEBASE + 1];
	const unsigned char *bits;
} font_c_t;

#endif /* KERNEL_PRIVATE */
