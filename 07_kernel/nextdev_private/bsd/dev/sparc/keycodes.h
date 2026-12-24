/*
 * bsd/dev/sparc/keycodes.h - kernel-private header (plan 1068).
 *
 * Not in the OPENSTEP 4.2 SDK and not in the reference trees.  The names are
 * those of bsd/dev/i386/keycodes.h (nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/keycodes.h; license judgement: D017); the table is
 * written from the original bytes (0xf011ffbc, 1024 bytes).  The notices of
 * that Darwin 0.1 file follow this comment (plan 1131, D430).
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

#ifdef KERNEL_PRIVATE

#ifndef	_KEYCODES_
#define	_KEYCODES_

#define	nul	0x000
#define	soh	0x001
#define	stx	0x002
#define	etx	0x003
#define	eot	0x004
#define	enq	0x005
#define	ack	0x006
#define	bel	0x007
#define	bs	0x008
#define	ht	0x009
#define	nl	0x00a
#define	vt	0x00b
#define	np	0x00c
#define	cr	0x00d
#define	so	0x00e
#define	si	0x00f
#define	dle	0x010
#define	dc1	0x011
#define	dc2	0x012
#define	dc3	0x013
#define	dc4	0x014
#define	nak	0x015
#define	syn	0x016
#define	etb	0x017
#define	can	0x018
#define	em	0x019
#define	sub	0x01a
#define	esc	0x01b
#define	fs	0x01c
#define	gs	0x01d
#define	rs	0x01e
#define	us	0x01f
#define	del	0x07f
#define	inv	0x100		/* invalid key code */
#define	dim	0x101
#define	quiet	0x102
#define	left	0x103
#define	down	0x104
#define	right	0x105
#define	up	0x106
#define	bright	0x107
#define	loud	0x108
#define	mouse_l	0x109
#define	ret	'\r'
#define	tab	'\t'

// The table maps the codes of the Type 5 keyboard to characters, two entries
// for a key: without and with shift.  The first _N_KEYCODES * 2 entries are
// used without the control key, the others with it.

#define	_N_KEYCODES	0x80
u_short ascii[_N_KEYCODES * 4] = {
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 00-03
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 04-07
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 08-0B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 0C-0F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 10-13
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 14-17
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 18-1B
	inv, inv,	esc, esc,	'1', '!',	'2', '@',	// 1C-1F
	'3', '#',	'4', '$',	'5', '%',	'6', '^',	// 20-23
	'7', '&',	'8', '*',	'9', '(',	'0', ')',	// 24-27
	'-', '_',	'=', '+',	'`', '~',	bs, bs,	// 28-2B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 2C-2F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 30-33
	inv, inv,	tab, tab,	'q', 'Q',	'w', 'W',	// 34-37
	'e', 'E',	'r', 'R',	't', 'T',	'y', 'Y',	// 38-3B
	'u', 'U',	'i', 'I',	'o', 'O',	'p', 'P',	// 3C-3F
	'[', '{',	']', '}',	del, del,	inv, inv,	// 40-43
	inv, inv,	'`', '~',	inv, inv,	'7', '7',	// 44-47
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 48-4B
	inv, inv,	'a', 'A',	's', 'S',	'd', 'D',	// 4C-4F
	'f', 'F',	'g', 'G',	'h', 'H',	'j', 'J',	// 50-53
	'k', 'K',	'l', 'L',	';', ':',	'\'', '"',	// 54-57
	'\\', '|',	ret, ret,	inv, inv,	inv, inv,	// 58-5B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 5C-5F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 60-63
	'z', 'Z',	'x', 'X',	'c', 'C',	'v', 'V',	// 64-67
	'b', 'B',	'n', 'N',	'm', 'M',	',', '<',	// 68-6B
	'.', '>',	'/', '?',	inv, inv,	nl, nl,	// 6C-6F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 70-73
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 74-77
	inv, inv,	' ', ' ',	inv, inv,	inv, inv,	// 78-7B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 7C-7F

	// with the control key
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 00-03
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 04-07
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 08-0B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 0C-0F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 10-13
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 14-17
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 18-1B
	inv, inv,	esc, esc,	'1', '!',	nul, nul,	// 1C-1F
	'3', '#',	'4', '$',	'5', '%',	rs, rs,	// 20-23
	'7', '&',	'8', '*',	'9', '(',	'0', ')',	// 24-27
	us, us,	'=', '+',	rs, rs,	bs, bs,	// 28-2B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 2C-2F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 30-33
	inv, inv,	tab, tab,	dc1, dc1,	etb, etb,	// 34-37
	enq, enq,	dc2, dc2,	dc4, dc4,	em, em,	// 38-3B
	nak, nak,	tab, tab,	si, si,	dle, dle,	// 3C-3F
	esc, esc,	gs, gs,	del, del,	inv, inv,	// 40-43
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 44-47
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 48-4B
	inv, inv,	soh, soh,	dc3, dc3,	eot, eot,	// 4C-4F
	ack, ack,	bel, bel,	bs, bs,	nl, nl,	// 50-53
	vt, vt,	np, np,	';', ':',	'\'', '"',	// 54-57
	fs, fs,	ret, ret,	inv, inv,	inv, inv,	// 58-5B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 5C-5F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 60-63
	sub, sub,	can, can,	etx, etx,	syn, syn,	// 64-67
	stx, stx,	so, so,	ret, ret,	',', '<',	// 68-6B
	'.', '>',	us, us,	inv, inv,	nl, nl,	// 6C-6F
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 70-73
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 74-77
	inv, inv,	nul, nul,	inv, inv,	inv, inv,	// 78-7B
	inv, inv,	inv, inv,	inv, inv,	inv, inv,	// 7C-7F
};

#endif	/* _KEYCODES_ */

#endif	/* KERNEL_PRIVATE */
