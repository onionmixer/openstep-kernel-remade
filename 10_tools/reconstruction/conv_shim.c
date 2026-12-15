/*
 * conv_shim.c -- plan 2001: host build support for the FPSP converter
 * 07_kernel/legacynext/mk/machdep/m68k/fpsp/conv.c (the legacy NS 3.x codebase).
 *
 * conv.c copies overlapping strings with strcpy(); the NeXT libc copied
 * front to back, a modern libc may not.  gen_fpsp.py compiles conv.c
 * unchanged with -Dstrcpy=conv_strcpy and links this file, so the host
 * converter gives the same output as conv built and run on OPENSTEP 4.2
 * (checked for all 42 .sa files, plan 2001).  Project-authored.
 */
#include <string.h>

char *
conv_strcpy(char *d, const char *s)
{
	memmove(d, s, strlen(s) + 1);
	return d;
}
