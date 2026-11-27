/*
 * next_table.c -- SPARC: machine_table_setokay and machine_table, the two functions of 07_kernel/src/machdep/i386/machdep.c
 * (lines 283-293) that the SPARC original has at 0xf009a098 (plan 956, D024, D237, D270); the original bytes chose them.
 */

#import <sys/types.h>

int
machine_table_setokay(int id)
{
	return (-1);
}

int
machine_table(int id, int index, caddr_t addr, int nel, u_int lel, int set)
{
	return (0);
}
