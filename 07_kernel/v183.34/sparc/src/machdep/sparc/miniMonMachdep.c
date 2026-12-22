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
 * Copyright (c) 1993 NeXT Computer, Inc.  All rights reserved.
 *
 * miniMonMachdep.c -- Machine-dependent code for mini-monitor.
 *
 * HISTORY
 * 04-Oct-1993		Curtis Galloway at NeXT
 *	Created.
 *
 */

/*
 * SPARC: the six mini-monitor entries of the SPARC original [0xf00947cc, 0xf00948ac) and its end-only _miniMonMDCommands
 * (0xf01128a0), written from the original bytes on the i386 bodies above this plan (plan 956, D024, D237, D270): miniMonReboot
 * calls boot(RB_BOOT, RB_NOSYNC, "") and miniMonGdb traps with "ta 8"; the i386 commands (backtrace, dump and their helpers) and
 * the <kern/thread.h> import are not in the SPARC original.  Lines marked plan 956 differ from the i386 file.
 */
#import <sys/reboot.h>
#import <kern/miniMonPrivate.h>

struct fsi_regs	*fptraprp;

miniMonCommand_t miniMonMDCommands[] =
{
    {0,0,0}	/* plan 956: the end entry only (the SPARC original has 40 B of zero there) */
};

/*
 * Reboot without sync.
 */
extern boolean_t
miniMonReboot(char *line)
{
    boot(RB_BOOT, RB_NOSYNC, "");	/* plan 956: the SPARC original calls boot, not keyboard_reboot */
    return FALSE;
}

/*
 * Halt with sync.
 */
extern boolean_t
miniMonHalt(char *line)
{
    reboot_mach(RB_HALT);
    return FALSE;
}

extern boolean_t
miniMonGdb(char *line)
{
    asm volatile("ta 8; nop");	/* plan 956: the SPARC original (0xf0094804) */
    return FALSE;
}

extern int
miniMonTryGetchar(void)
{
    return kmtrygetc();
}

extern int
miniMonGetchar(void)
{
    register int c;
    do {
	c = kmtrygetc();
    } while (c == NO_CHAR);
    switch (c) {
    case '\177':
	c = '\b';
	break;
    case '\r':
	kmputc(0,'\r');
	c = '\n';
	break;
    case 'u'&037:
	c = '\025';
	break;
    default:
	break;
    }
    kmputc(0,c);
    return c;
}

extern void
miniMonPutchar(int c)
{
    kmputc(0,c);
}
