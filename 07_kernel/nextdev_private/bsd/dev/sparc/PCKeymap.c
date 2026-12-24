/*
 * bsd/dev/sparc/PCKeymap.c - kernel-private data file (the default Type 5 keymap, #imported by EventSrcPCKeyboard.m) (plan 1065).
 *
 * The data are the 858 bytes at 0xf00f8e90 of the OPENSTEP 4.2 SPARC kernel, written out in the form of
 * 07 bsd/dev/i386/PCKeymap.c.  The file name follows the i386 one; the original's is not known.
 * The text is nearly the same as Darwin 0.1 kernel/bsd/dev/i386/PCKeymap.c
 * but for the data; kept as project-authored under D030/D032.  The notices
 * of that file follow this comment (plan 1131, D430; license judgement:
 * D017).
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
/* Copyright (c) 1992 NeXT Computer, Inc.  All rights reserverd
 */
/* Modified 2026-12-24: see 07_kernel/MODIFICATIONS.md */

#import	<bsd/dev/event.h>
#import	<bsd/dev/ev_keymap.h>

#define	CTRL(c)	((c)&037)

static const unsigned char PCDefaultKeymap[] = {
0x00, 0x00,	/* char file format */
6,		/* Modifier key definitions */
	0x01, 0x02,	0x63, 0x6e,	/* Shift, 2 key(s) */
	0x02, 0x01,	0x4c,	/* Ctrl, 1 key(s) */
	0x03, 0x02,	0x13, 0x43,	/* Alt, 2 key(s) */
	0x04, 0x02,	0x78, 0x7a,	/* Cmd, 2 key(s) */
	0x05, 0x15,	0x5e, 0x32, 0x5a, 0x70, 0x71, 0x72, 0x5b, 0x5c, 0x5d,
			0x7d, 0x44, 0x45, 0x46, 0x62, 0x2e, 0x2f, 0x47, 0x14,
			0x1b, 0x18, 0x1c,	/* NumPad, 21 key(s) */
	0x06, 0x02,	0x05, 0x76,	/* Help, 2 key(s) */
128,		/* Key Definitions */
	0xff,	/* Key 0x00 unassigned */
	0xff,	/* Key 0x01 unassigned */
	0xff,	/* Key 0x02 unassigned */
	0xff,	/* Key 0x03 unassigned */
	0xff,	/* Key 0x04 unassigned */
	0xff,	/* Key 0x05 unassigned */
	0xff,	/* Key 0x06 unassigned */
	0xff,	/* Key 0x07 unassigned */
	0xff,	/* Key 0x08 unassigned */
	0xff,	/* Key 0x09 unassigned */
	0xff,	/* Key 0x0a unassigned */
	0xff,	/* Key 0x0b unassigned */
	0xff,	/* Key 0x0c unassigned */
	0xff,	/* Key 0x0d unassigned */
	0xff,	/* Key 0x0e unassigned */
	0xff,	/* Key 0x0f unassigned */
	0xff,	/* Key 0x10 unassigned */
	0xff,	/* Key 0x11 unassigned */
	0xff,	/* Key 0x12 unassigned */
	0xff,	/* Key 0x13 unassigned */
	/* Key 0x14 modifier key mask bits (0x00) */
	0,
		NX_SYMBOLSET, 0xad,	/* all */
	0xff,	/* Key 0x15 unassigned */
	0xff,	/* Key 0x16 unassigned */
	0xff,	/* Key 0x17 unassigned */
	/* Key 0x18 modifier key mask bits (0x00) */
	0,
		NX_SYMBOLSET, 0xac,	/* all */
	0xff,	/* Key 0x19 unassigned */
	0xff,	/* Key 0x1a unassigned */
	/* Key 0x1b modifier key mask bits (0x00) */
	0,
		NX_SYMBOLSET, 0xaf,	/* all */
	/* Key 0x1c modifier key mask bits (0x00) */
	0,
		NX_SYMBOLSET, 0xae,	/* all */
	/* Key 0x1d modifier key mask bits (0x02) */
	(1<<NX_MODIFIERKEY_SHIFT),
		NX_ASCIISET, CTRL('['),	/* no flags */
		NX_ASCIISET, '~',	/* Shift */
	/* Key 0x1e modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '1',	/* no flags */
		NX_ASCIISET, '!',	/* Shift */
		NX_SYMBOLSET, 0xad,	/* Alt */
		NX_ASCIISET, 0xa1,	/* Shift Alt */
	/* Key 0x1f modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '2',	/* no flags */
		NX_ASCIISET, '@',	/* Shift */
		NX_ASCIISET, CTRL('@'),	/* Ctrl */
		NX_ASCIISET, CTRL('@'),	/* Shift Ctrl */
		NX_ASCIISET, 0xb2,	/* Alt */
		NX_ASCIISET, 0xb3,	/* Shift Alt */
		NX_ASCIISET, CTRL('@'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('@'),	/* Shift Ctrl Alt */
	/* Key 0x20 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '3',	/* no flags */
		NX_ASCIISET, '#',	/* Shift */
		NX_ASCIISET, 0xa3,	/* Alt */
		NX_SYMBOLSET, 0xba,	/* Shift Alt */
	/* Key 0x21 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '4',	/* no flags */
		NX_ASCIISET, '$',	/* Shift */
		NX_ASCIISET, 0xa2,	/* Alt */
		NX_ASCIISET, 0xa8,	/* Shift Alt */
	/* Key 0x22 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '5',	/* no flags */
		NX_ASCIISET, '%',	/* Shift */
		NX_SYMBOLSET, 0xa5,	/* Alt */
		NX_ASCIISET, 0xbd,	/* Shift Alt */
	/* Key 0x23 modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '6',	/* no flags */
		NX_ASCIISET, '^',	/* Shift */
		NX_ASCIISET, CTRL('^'),	/* Ctrl */
		NX_ASCIISET, CTRL('^'),	/* Shift Ctrl */
		NX_ASCIISET, 0xb6,	/* Alt */
		NX_ASCIISET, 0xc3,	/* Shift Alt */
		NX_ASCIISET, CTRL('^'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('^'),	/* Shift Ctrl Alt */
	/* Key 0x24 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '7',	/* no flags */
		NX_ASCIISET, '&',	/* Shift */
		NX_ASCIISET, 0xb7,	/* Alt */
		NX_SYMBOLSET, 0xab,	/* Shift Alt */
	/* Key 0x25 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '8',	/* no flags */
		NX_ASCIISET, '*',	/* Shift */
		NX_SYMBOLSET, 0xb0,	/* Alt */
		NX_ASCIISET, 0xb4,	/* Shift Alt */
	/* Key 0x26 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '9',	/* no flags */
		NX_ASCIISET, '(',	/* Shift */
		NX_ASCIISET, 0xac,	/* Alt */
		NX_ASCIISET, 0xab,	/* Shift Alt */
	/* Key 0x27 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '0',	/* no flags */
		NX_ASCIISET, ')',	/* Shift */
		NX_ASCIISET, 0xad,	/* Alt */
		NX_ASCIISET, 0xbb,	/* Shift Alt */
	/* Key 0x28 modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '-',	/* no flags */
		NX_ASCIISET, '_',	/* Shift */
		NX_ASCIISET, CTRL('_'),	/* Ctrl */
		NX_ASCIISET, CTRL('_'),	/* Shift Ctrl */
		NX_ASCIISET, 0xb1,	/* Alt */
		NX_ASCIISET, 0xd0,	/* Shift Alt */
		NX_ASCIISET, CTRL('_'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('_'),	/* Shift Ctrl Alt */
	/* Key 0x29 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '=',	/* no flags */
		NX_ASCIISET, '+',	/* Shift */
		NX_SYMBOLSET, 0xb9,	/* Alt */
		NX_SYMBOLSET, 0xb1,	/* Shift Alt */
	/* Key 0x2a modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '`',	/* no flags */
		NX_ASCIISET, '~',	/* Shift */
		NX_ASCIISET, '`',	/* Alt */
		NX_SYMBOLSET, 0xbb,	/* Shift Alt */
	/* Key 0x2b modifier key mask bits (0x02) */
	(1<<NX_MODIFIERKEY_SHIFT),
		NX_ASCIISET, 0x7f,	/* no flags */
		NX_ASCIISET, CTRL('H'),	/* Shift */
	0xff,	/* Key 0x2c unassigned */
	0xff,	/* Key 0x2d unassigned */
	0xff,	/* Key 0x2e unassigned */
	0xff,	/* Key 0x2f unassigned */
	0xff,	/* Key 0x30 unassigned */
	0xff,	/* Key 0x31 unassigned */
	0xff,	/* Key 0x32 unassigned */
	0xff,	/* Key 0x33 unassigned */
	0xff,	/* Key 0x34 unassigned */
	/* Key 0x35 modifier key mask bits (0x02) */
	(1<<NX_MODIFIERKEY_SHIFT),
		NX_ASCIISET, CTRL('I'),	/* no flags */
		NX_ASCIISET, CTRL('Y'),	/* Shift */
	/* Key 0x36 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'q',	/* no flags */
		NX_ASCIISET, 'Q',	/* Lock */
		NX_ASCIISET, CTRL('Q'),	/* Ctrl */
		NX_ASCIISET, CTRL('Q'),	/* Lock Ctrl */
		NX_ASCIISET, 0xfa,	/* Alt */
		NX_ASCIISET, 0xea,	/* Lock Alt */
		NX_ASCIISET, CTRL('Q'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('Q'),	/* Lock Ctrl Alt */
	/* Key 0x37 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'w',	/* no flags */
		NX_ASCIISET, 'W',	/* Lock */
		NX_ASCIISET, CTRL('W'),	/* Ctrl */
		NX_ASCIISET, CTRL('W'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xc8,	/* Alt */
		NX_SYMBOLSET, 0xc7,	/* Lock Alt */
		NX_ASCIISET, CTRL('W'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('W'),	/* Lock Ctrl Alt */
	/* Key 0x38 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'e',	/* no flags */
		NX_ASCIISET, 'E',	/* Lock */
		NX_ASCIISET, CTRL('E'),	/* Ctrl */
		NX_ASCIISET, CTRL('E'),	/* Lock Ctrl */
		NX_ASCIISET, 0xc2,	/* Alt */
		NX_ASCIISET, 0xc5,	/* Lock Alt */
		NX_ASCIISET, CTRL('E'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('E'),	/* Lock Ctrl Alt */
	/* Key 0x39 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'r',	/* no flags */
		NX_ASCIISET, 'R',	/* Lock */
		NX_ASCIISET, CTRL('R'),	/* Ctrl */
		NX_ASCIISET, CTRL('R'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xe2,	/* Alt */
		NX_SYMBOLSET, 0xd2,	/* Lock Alt */
		NX_ASCIISET, CTRL('R'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('R'),	/* Lock Ctrl Alt */
	/* Key 0x3a modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 't',	/* no flags */
		NX_ASCIISET, 'T',	/* Lock */
		NX_ASCIISET, CTRL('T'),	/* Ctrl */
		NX_ASCIISET, CTRL('T'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xe4,	/* Alt */
		NX_SYMBOLSET, 0xd4,	/* Lock Alt */
		NX_ASCIISET, CTRL('T'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('T'),	/* Lock Ctrl Alt */
	/* Key 0x3b modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'y',	/* no flags */
		NX_ASCIISET, 'Y',	/* Lock */
		NX_ASCIISET, CTRL('Y'),	/* Ctrl */
		NX_ASCIISET, CTRL('Y'),	/* Lock Ctrl */
		NX_ASCIISET, 0xa5,	/* Alt */
		NX_SYMBOLSET, 0xdb,	/* Lock Alt */
		NX_ASCIISET, CTRL('Y'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('Y'),	/* Lock Ctrl Alt */
	/* Key 0x3c modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'u',	/* no flags */
		NX_ASCIISET, 'U',	/* Lock */
		NX_ASCIISET, CTRL('U'),	/* Ctrl */
		NX_ASCIISET, CTRL('U'),	/* Lock Ctrl */
		NX_ASCIISET, 0xc8,	/* Alt */
		NX_ASCIISET, 0xcd,	/* Lock Alt */
		NX_ASCIISET, CTRL('U'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('U'),	/* Lock Ctrl Alt */
	/* Key 0x3d modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'i',	/* no flags */
		NX_ASCIISET, 'I',	/* Lock */
		NX_ASCIISET, CTRL('I'),	/* Ctrl */
		NX_ASCIISET, CTRL('I'),	/* Lock Ctrl */
		NX_ASCIISET, 0xc1,	/* Alt */
		NX_ASCIISET, 0xf5,	/* Lock Alt */
		NX_ASCIISET, CTRL('I'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('I'),	/* Lock Ctrl Alt */
	/* Key 0x3e modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'o',	/* no flags */
		NX_ASCIISET, 'O',	/* Lock */
		NX_ASCIISET, CTRL('O'),	/* Ctrl */
		NX_ASCIISET, CTRL('O'),	/* Lock Ctrl */
		NX_ASCIISET, 0xf9,	/* Alt */
		NX_ASCIISET, 0xe9,	/* Lock Alt */
		NX_ASCIISET, CTRL('O'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('O'),	/* Lock Ctrl Alt */
	/* Key 0x3f modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'p',	/* no flags */
		NX_ASCIISET, 'P',	/* Lock */
		NX_ASCIISET, CTRL('P'),	/* Ctrl */
		NX_ASCIISET, CTRL('P'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0x70,	/* Alt */
		NX_SYMBOLSET, 0x50,	/* Lock Alt */
		NX_ASCIISET, CTRL('P'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('P'),	/* Lock Ctrl Alt */
	/* Key 0x40 modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '[',	/* no flags */
		NX_ASCIISET, '{',	/* Shift */
		NX_ASCIISET, CTRL('['),	/* Ctrl */
		NX_ASCIISET, CTRL('['),	/* Shift Ctrl */
		NX_ASCIISET, '`',	/* Alt */
		NX_ASCIISET, 0xaa,	/* Shift Alt */
		NX_ASCIISET, CTRL('['),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('['),	/* Shift Ctrl Alt */
	/* Key 0x41 modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, ']',	/* no flags */
		NX_ASCIISET, '}',	/* Shift */
		NX_ASCIISET, CTRL(']'),	/* Ctrl */
		NX_ASCIISET, CTRL(']'),	/* Shift Ctrl */
		NX_ASCIISET, '\'',	/* Alt */
		NX_ASCIISET, 0xba,	/* Shift Alt */
		NX_ASCIISET, CTRL(']'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL(']'),	/* Shift Ctrl Alt */
	0xff,	/* Key 0x42 unassigned */
	0xff,	/* Key 0x43 unassigned */
	0xff,	/* Key 0x44 unassigned */
	0xff,	/* Key 0x45 unassigned */
	0xff,	/* Key 0x46 unassigned */
	0xff,	/* Key 0x47 unassigned */
	0xff,	/* Key 0x48 unassigned */
	0xff,	/* Key 0x49 unassigned */
	0xff,	/* Key 0x4a unassigned */
	0xff,	/* Key 0x4b unassigned */
	0xff,	/* Key 0x4c unassigned */
	/* Key 0x4d modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'a',	/* no flags */
		NX_ASCIISET, 'A',	/* Lock */
		NX_ASCIISET, CTRL('A'),	/* Ctrl */
		NX_ASCIISET, CTRL('A'),	/* Lock Ctrl */
		NX_ASCIISET, 0xca,	/* Alt */
		NX_ASCIISET, 0xc7,	/* Lock Alt */
		NX_ASCIISET, CTRL('A'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('A'),	/* Lock Ctrl Alt */
	/* Key 0x4e modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 's',	/* no flags */
		NX_ASCIISET, 'S',	/* Lock */
		NX_ASCIISET, CTRL('S'),	/* Ctrl */
		NX_ASCIISET, CTRL('S'),	/* Lock Ctrl */
		NX_ASCIISET, 0xfb,	/* Alt */
		NX_ASCIISET, 0xa7,	/* Lock Alt */
		NX_ASCIISET, CTRL('S'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('S'),	/* Lock Ctrl Alt */
	/* Key 0x4f modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'd',	/* no flags */
		NX_ASCIISET, 'D',	/* Lock */
		NX_ASCIISET, CTRL('D'),	/* Ctrl */
		NX_ASCIISET, CTRL('D'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0x44,	/* Alt */
		NX_SYMBOLSET, 0xb6,	/* Lock Alt */
		NX_ASCIISET, CTRL('D'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('D'),	/* Lock Ctrl Alt */
	/* Key 0x50 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'f',	/* no flags */
		NX_ASCIISET, 'F',	/* Lock */
		NX_ASCIISET, CTRL('F'),	/* Ctrl */
		NX_ASCIISET, CTRL('F'),	/* Lock Ctrl */
		NX_ASCIISET, 0xa6,	/* Alt */
		NX_SYMBOLSET, 0xac,	/* Lock Alt */
		NX_ASCIISET, CTRL('F'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('F'),	/* Lock Ctrl Alt */
	/* Key 0x51 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'g',	/* no flags */
		NX_ASCIISET, 'G',	/* Lock */
		NX_ASCIISET, CTRL('G'),	/* Ctrl */
		NX_ASCIISET, CTRL('G'),	/* Lock Ctrl */
		NX_ASCIISET, 0xf1,	/* Alt */
		NX_ASCIISET, 0xe1,	/* Lock Alt */
		NX_ASCIISET, CTRL('G'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('G'),	/* Lock Ctrl Alt */
	/* Key 0x52 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'h',	/* no flags */
		NX_ASCIISET, 'H',	/* Lock */
		NX_ASCIISET, CTRL('H'),	/* Ctrl */
		NX_ASCIISET, CTRL('H'),	/* Lock Ctrl */
		NX_ASCIISET, 0xe3,	/* Alt */
		NX_ASCIISET, 0xeb,	/* Lock Alt */
		NX_ASCIISET, CTRL('@'),	/* Ctrl Alt */
		0x18, 0x00,	/* Lock Ctrl Alt */
	/* Key 0x53 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'j',	/* no flags */
		NX_ASCIISET, 'J',	/* Lock */
		NX_ASCIISET, CTRL('J'),	/* Ctrl */
		NX_ASCIISET, CTRL('J'),	/* Lock Ctrl */
		NX_ASCIISET, 0xc6,	/* Alt */
		NX_ASCIISET, 0xae,	/* Lock Alt */
		NX_ASCIISET, CTRL('J'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('J'),	/* Lock Ctrl Alt */
	/* Key 0x54 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'k',	/* no flags */
		NX_ASCIISET, 'K',	/* Lock */
		NX_ASCIISET, CTRL('K'),	/* Ctrl */
		NX_ASCIISET, CTRL('K'),	/* Lock Ctrl */
		NX_ASCIISET, 0xce,	/* Alt */
		NX_ASCIISET, 0xaf,	/* Lock Alt */
		NX_ASCIISET, CTRL('K'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('K'),	/* Lock Ctrl Alt */
	/* Key 0x55 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'l',	/* no flags */
		NX_ASCIISET, 'L',	/* Lock */
		NX_ASCIISET, CTRL('L'),	/* Ctrl */
		NX_ASCIISET, CTRL('L'),	/* Lock Ctrl */
		NX_ASCIISET, 0xf8,	/* Alt */
		NX_ASCIISET, 0xe8,	/* Lock Alt */
		NX_ASCIISET, CTRL('L'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('L'),	/* Lock Ctrl Alt */
	/* Key 0x56 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, ';',	/* no flags */
		NX_ASCIISET, ':',	/* Shift */
		NX_SYMBOLSET, 0xb2,	/* Alt */
		NX_SYMBOLSET, 0xa2,	/* Shift Alt */
	/* Key 0x57 modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '\'',	/* no flags */
		NX_ASCIISET, '"',	/* Shift */
		NX_ASCIISET, 0xa9,	/* Alt */
		NX_SYMBOLSET, 0xae,	/* Shift Alt */
	/* Key 0x58 modifier key mask bits (0x0e) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '\\',	/* no flags */
		NX_ASCIISET, '|',	/* Shift */
		NX_ASCIISET, CTRL('\\'),	/* Ctrl */
		NX_ASCIISET, CTRL('\\'),	/* Shift Ctrl */
		NX_ASCIISET, 0xe3,	/* Alt */
		NX_ASCIISET, 0xeb,	/* Shift Alt */
		NX_ASCIISET, CTRL('\\'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('\\'),	/* Shift Ctrl Alt */
	/* Key 0x59 modifier key mask bits (0x10) */
	(1<<NX_MODIFIERKEY_COMMAND),
		NX_ASCIISET, CTRL('M'),	/* no flags */
		NX_ASCIISET, CTRL('C'),	/* Cmd */
	0xff,	/* Key 0x5a unassigned */
	0xff,	/* Key 0x5b unassigned */
	0xff,	/* Key 0x5c unassigned */
	0xff,	/* Key 0x5d unassigned */
	0xff,	/* Key 0x5e unassigned */
	0xff,	/* Key 0x5f unassigned */
	0xff,	/* Key 0x60 unassigned */
	0xff,	/* Key 0x61 unassigned */
	0xff,	/* Key 0x62 unassigned */
	0xff,	/* Key 0x63 unassigned */
	/* Key 0x64 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'z',	/* no flags */
		NX_ASCIISET, 'Z',	/* Lock */
		NX_ASCIISET, CTRL('Z'),	/* Ctrl */
		NX_ASCIISET, CTRL('Z'),	/* Lock Ctrl */
		NX_ASCIISET, 0xcf,	/* Alt */
		NX_SYMBOLSET, 0x57,	/* Lock Alt */
		NX_ASCIISET, CTRL('Z'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('Z'),	/* Lock Ctrl Alt */
	/* Key 0x65 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'x',	/* no flags */
		NX_ASCIISET, 'X',	/* Lock */
		NX_ASCIISET, CTRL('X'),	/* Ctrl */
		NX_ASCIISET, CTRL('X'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xb4,	/* Alt */
		NX_SYMBOLSET, 0xce,	/* Lock Alt */
		NX_ASCIISET, CTRL('X'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('X'),	/* Lock Ctrl Alt */
	/* Key 0x66 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'c',	/* no flags */
		NX_ASCIISET, 'C',	/* Lock */
		NX_ASCIISET, CTRL('C'),	/* Ctrl */
		NX_ASCIISET, CTRL('C'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xe3,	/* Alt */
		NX_SYMBOLSET, 0xd3,	/* Lock Alt */
		NX_ASCIISET, CTRL('C'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('C'),	/* Lock Ctrl Alt */
	/* Key 0x67 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'v',	/* no flags */
		NX_ASCIISET, 'V',	/* Lock */
		NX_ASCIISET, CTRL('V'),	/* Ctrl */
		NX_ASCIISET, CTRL('V'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xd6,	/* Alt */
		NX_SYMBOLSET, 0xe0,	/* Lock Alt */
		NX_ASCIISET, CTRL('V'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('V'),	/* Lock Ctrl Alt */
	/* Key 0x68 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'b',	/* no flags */
		NX_ASCIISET, 'B',	/* Lock */
		NX_ASCIISET, CTRL('B'),	/* Ctrl */
		NX_ASCIISET, CTRL('B'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0xe5,	/* Alt */
		NX_SYMBOLSET, 0xf2,	/* Lock Alt */
		NX_ASCIISET, CTRL('B'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('B'),	/* Lock Ctrl Alt */
	/* Key 0x69 modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'n',	/* no flags */
		NX_ASCIISET, 'N',	/* Lock */
		NX_ASCIISET, CTRL('N'),	/* Ctrl */
		NX_ASCIISET, CTRL('N'),	/* Lock Ctrl */
		NX_ASCIISET, 0xc4,	/* Alt */
		NX_SYMBOLSET, 0xaf,	/* Lock Alt */
		NX_ASCIISET, CTRL('N'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('N'),	/* Lock Ctrl Alt */
	/* Key 0x6a modifier key mask bits (0x0d) */
	(1<<NX_MODIFIERKEY_ALPHALOCK)|(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, 'm',	/* no flags */
		NX_ASCIISET, 'M',	/* Lock */
		NX_ASCIISET, CTRL('M'),	/* Ctrl */
		NX_ASCIISET, CTRL('M'),	/* Lock Ctrl */
		NX_SYMBOLSET, 0x6d,	/* Alt */
		NX_SYMBOLSET, 0xd8,	/* Lock Alt */
		NX_ASCIISET, CTRL('M'),	/* Ctrl Alt */
		NX_ASCIISET, CTRL('M'),	/* Lock Ctrl Alt */
	/* Key 0x6b modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, ',',	/* no flags */
		NX_ASCIISET, '<',	/* Shift */
		NX_ASCIISET, 0xcb,	/* Alt */
		NX_SYMBOLSET, 0xa3,	/* Shift Alt */
	/* Key 0x6c modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '.',	/* no flags */
		NX_ASCIISET, '>',	/* Shift */
		NX_ASCIISET, 0xbc,	/* Alt */
		NX_SYMBOLSET, 0xb3,	/* Shift Alt */
	/* Key 0x6d modifier key mask bits (0x0a) */
	(1<<NX_MODIFIERKEY_SHIFT)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, '/',	/* no flags */
		NX_ASCIISET, '?',	/* Shift */
		NX_SYMBOLSET, 0xb8,	/* Alt */
		NX_ASCIISET, 0xbf,	/* Shift Alt */
	0xff,	/* Key 0x6e unassigned */
	0xff,	/* Key 0x6f unassigned */
	0xff,	/* Key 0x70 unassigned */
	0xff,	/* Key 0x71 unassigned */
	0xff,	/* Key 0x72 unassigned */
	0xff,	/* Key 0x73 unassigned */
	0xff,	/* Key 0x74 unassigned */
	0xff,	/* Key 0x75 unassigned */
	0xff,	/* Key 0x76 unassigned */
	0xff,	/* Key 0x77 unassigned */
	0xff,	/* Key 0x78 unassigned */
	/* Key 0x79 modifier key mask bits (0x0c) */
	(1<<NX_MODIFIERKEY_CONTROL)|(1<<NX_MODIFIERKEY_ALTERNATE),
		NX_ASCIISET, ' ',	/* no flags */
		NX_ASCIISET, CTRL('@'),	/* Ctrl */
		NX_ASCIISET, 0x80,	/* Alt */
		NX_ASCIISET, CTRL('@'),	/* Ctrl Alt */
	0xff,	/* Key 0x7a unassigned */
	0xff,	/* Key 0x7b unassigned */
	0xff,	/* Key 0x7c unassigned */
	0xff,	/* Key 0x7d unassigned */
	0xff,	/* Key 0x7e unassigned */
	0xff,	/* Key 0x7f unassigned */
0,		/* Sequence Definitions */
9,		/* special keys */
	0x00, 0x2c,	/* Sound Up */
	0x01, 0x42,	/* Sound Down */
	0x02, 0x60,	/* Brightness Up */
	0x03, 0x7b,	/* Brightness Down */
	0x04, 0x77,	/* Caps Lock */
	0x05, 0x05,	/* Help Key */
	0x06, 0x30,	/* Power Key */
	0x07, 0x14,	/* Up Arrow */
	0x08, 0x1b	/* Down Arrow */
};
