/*
 * machdep/sparc/simple_lock.c -- simple_lock_init(), simple_lock() and
 * simple_unlock() as functions, and print_debug_msg().
 *
 * Authored for this project (D024, D237; plans 1029 and 1030; D367,
 * D368), text [0xf00a32a0, 0xf00a32fc) of the original OPENSTEP 4.2 SPARC
 * kernel.  The three lock functions come from the NeXT header
 * mach/sparc/simple_lock.h, which makes functions that are not inline when
 * DEFINE_SIMPLE_LOCK_PRIMS is defined before its first import.  The header is
 * not part of this repository.  print_debug_msg() is empty in the original;
 * the bytes do not decide that it was in this file.  The file name is
 * provisional.
 * The division of [0xf00a14a8, 0xf00a32fc) into pmap_srmmu.c and
 * simple_lock.c is the user choice (D368); one file with the four lock file
 * functions written out after the others gives the same bytes.
 */

#define	DEFINE_SIMPLE_LOCK_PRIMS
#import <mach/machine/simple_lock.h>

void
print_debug_msg()
{
}
