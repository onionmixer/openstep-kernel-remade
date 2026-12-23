/*
 * BasicConsole.c -- the console that writes characters with the boot PROM
 * (OPENSTEP 4.2 SPARC kernel): text [0xf00bdce4, 0xf00bdef0), no data.
 *
 * Authored for this project (D024, D237; plans 1043 and 1044; D381, D382):
 * written from the original SPARC bytes.
 *
 * The bytes do not show which file the first seven functions (con_null0()
 * to con_null2(), 200 bytes) were in: no call, address word or address
 * built by instructions in the original kernel was found to lead to them,
 * and only FPMsg() has a symbol.  That they are here is a choice.
 * is_upper(), is_lower() and get_number() do the same as kd_isupper(),
 * kd_islower() and kd_atoi() of Mach4 i386at/kd.c, the nearest reference
 * text that was found; like kd_atoi(), get_number() stores -1 when there is
 * no digit and returns the number of characters used.  Their text was
 * written from the bytes before it was compared with that file.  The
 * notices of that file (its lines 1-75) follow this comment (plan 1123;
 * license judgement: D017).
 *
 * Kept as the original has them: BasicInit() does nothing; BasicGetSize()
 * reads the configuration memory at the fixed address 0xfeffe000.
 *
 * The file name is that of the x86 file with BasicAllocateConsole(); it and
 * the names of the static functions, of the structure, of its fields and of
 * the macros are provisional.
 */

/* 
 * Mach Operating System
 * Copyright (c) 1991,1990,1989 Carnegie Mellon University
 * All Rights Reserved.
 * 
 * Permission to use, copy, modify and distribute this software and its
 * documentation is hereby granted, provided that both the copyright
 * notice and this permission notice appear in all copies of the
 * software, derivative works or modified versions, and any portions
 * thereof, and that both notices appear in supporting documentation.
 * 
 * CARNEGIE MELLON ALLOWS FREE USE OF THIS SOFTWARE IN ITS "AS IS"
 * CONDITION.  CARNEGIE MELLON DISCLAIMS ANY LIABILITY OF ANY KIND FOR
 * ANY DAMAGES WHATSOEVER RESULTING FROM THE USE OF THIS SOFTWARE.
 * 
 * Carnegie Mellon requests users of this software to return to
 * 
 *  Software Distribution Coordinator  or  Software.Distribution@CS.CMU.EDU
 *  School of Computer Science
 *  Carnegie Mellon University
 *  Pittsburgh PA 15213-3890
 * 
 * any improvements or extensions that they make and grant Carnegie Mellon
 * the rights to redistribute these changes.
 */
/* 
 *	Olivetti Mach Console driver v0.0
 *	Copyright Ing. C. Olivetti & C. S.p.A. 1988, 1989
 *	All rights reserved.
 *
 */ 
/*
  Copyright 1988, 1989 by Olivetti Advanced Technology Center, Inc.,
Cupertino, California.

		All Rights Reserved

  Permission to use, copy, modify, and distribute this software and
its documentation for any purpose and without fee is hereby
granted, provided that the above copyright notice appears in all
copies and that both the copyright notice and this permission notice
appear in supporting documentation, and that the name of Olivetti
not be used in advertising or publicity pertaining to distribution
of the software without specific, written prior permission.

  OLIVETTI DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE
INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS,
IN NO EVENT SHALL OLIVETTI BE LIABLE FOR ANY SPECIAL, INDIRECT, OR
CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
LOSS OF USE, DATA OR PROFITS, WHETHER IN ACTION OF CONTRACT,
NEGLIGENCE, OR OTHER TORTIOUS ACTION, ARISING OUR OF OR IN CONNECTION
WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
*/

/*
  Copyright 1988, 1989 by Intel Corporation, Santa Clara, California.

		All Rights Reserved

Permission to use, copy, modify, and distribute this software and
its documentation for any purpose and without fee is hereby
granted, provided that the above copyright notice appears in all
copies and that both the copyright notice and this permission notice
appear in supporting documentation, and that the name of Intel
not be used in advertising or publicity pertaining to distribution
of the software without specific, written prior permission.

INTEL DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE
INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS,
IN NO EVENT SHALL INTEL BE LIABLE FOR ANY SPECIAL, INDIRECT, OR
CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
LOSS OF USE, DATA OR PROFITS, WHETHER IN ACTION OF CONTRACT,
NEGLIGENCE, OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION
WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
*/

#import <mach/boolean.h>
#import <sys/types.h>
#import <bsd/dev/i386/ConsoleSupport.h>

extern void	*IOMalloc(int);
extern void	IOFree(void *, int);


static void
con_null0()
{
}

void
FPMsg()
{
}

static int
is_upper(char c)
{
	if (c >= 'A' && c <= 'Z')
		return (1);
	return (0);
}

static int
is_lower(char c)
{
	if (c >= 'a' && c <= 'z')
		return (1);
	return (0);
}

/*
 * Read a decimal number; returns the number of characters used.  The value
 * is -1 when there is no digit.
 */
static int
get_number(unsigned char *s, int *value)
{
	unsigned char	*start;
	int		n;

	n = 0;
	for (start = s; *s >= '0' && *s <= '9'; s++)
		n = n * 10 + (*s - '0');
	if (start == s)
		*value = -1;
	else
		*value = n;
	return (s - start);
}

static void
con_null1()
{
}

static void
con_null2()
{
}

/*
 * The configuration memory holds the size of the PROM's text screen.
 */
struct con_eeprom {
	char		pad0[22];
	unsigned char	kind;		/* +22 */
	char		pad23[57];
	char		columns;	/* +80 */
	char		rows;		/* +81 */
};
#define	CON_EEPROM	((struct con_eeprom *) 0xfeffe000)
#define	CON_KIND_SIZE	19		/* columns and rows are valid */

#define	MIN_SIZE	10
#define	DEF_COLUMNS	80
#define	MAX_COLUMNS	120
#define	DEF_ROWS	34
#define	MAX_ROWS	48

extern int	spl7(void), splx(int);
extern int	prom_putchar();

static void
BasicFree(IOConsoleInfo *console)
{
	IOFree(console, sizeof (IOConsoleInfo));
}

static void
BasicInit(IOConsoleInfo *console, ScreenMode mode, boolean_t initScreen,
    boolean_t initWindow, const char *title)
{
}

static void
BasicPutC(IOConsoleInfo *console, char c)
{
	int	s;

	s = spl7();
	prom_putchar(c);
	splx(s);
}

static void
BasicGetSize(IOConsoleInfo *console, struct ConsoleSize *size)
{
	unsigned short	columns = DEF_COLUMNS;
	unsigned short	rows = DEF_ROWS;

	if (CON_EEPROM->kind == CON_KIND_SIZE) {
		columns = CON_EEPROM->columns;
		if (columns < MIN_SIZE)
			columns = DEF_COLUMNS;
		else if (columns > MAX_COLUMNS)
			columns = MAX_COLUMNS;
		rows = CON_EEPROM->rows;
		if (rows < MIN_SIZE)
			rows = DEF_ROWS;
		else if (rows > MAX_ROWS)
			rows = MAX_ROWS;
	}
	size->cols = columns;
	size->rows = rows;
	size->pixel_width = 0;
	size->pixel_height = 0;
}

IOConsoleInfo *
BasicAllocateConsole()
{
	IOConsoleInfo	*console;

	console = (IOConsoleInfo *) IOMalloc(sizeof (IOConsoleInfo));
	if (console == 0)
		return (0);
	console->Free = BasicFree;
	console->Init = BasicInit;
	console->Restore = 0;
	console->DrawRect = 0;
	console->EraseRect = 0;
	console->PutC = BasicPutC;
	console->GetSize = BasicGetSize;
	return (console);
}
