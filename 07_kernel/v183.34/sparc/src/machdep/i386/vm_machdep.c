/*
 * vm_machdep.c -- SPARC: written for this project from the original SPARC mach_kernel bytes (plan 949, D024, D237, D263);
 * project text, not recovered original source.
 */

#import <sys/types.h>

extern int pmap_move_page();

pagemove(from, to, size)
	caddr_t from, to;
	int size;
{
	return (pmap_move_page(from, to, size));
}
