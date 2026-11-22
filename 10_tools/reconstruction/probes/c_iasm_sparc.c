/* c_iasm_sparc.c -- probe (plan 792): SPARC inline asm operands and constraints.
 * Project-authored; the constraint letters are general GCC SPARC ones, not taken from
 * any NeXT SPARC kernel source. */
int
kr_ia_add(int a, int b)
{
	int r;

	asm("add %1,%2,%0" : "=r" (r) : "r" (a), "r" (b));
	return r;
}

int
kr_ia_imm(int a)
{
	int r;

	asm("add %1,%2,%0" : "=r" (r) : "r" (a), "I" (100));
	return r;
}

int
kr_ia_tied(int a)
{
	asm("add %0,1,%0" : "=r" (a) : "0" (a));
	return a;
}

int
kr_ia_load(int *p)
{
	int r;

	asm volatile ("ld %1,%0" : "=r" (r) : "m" (*p));
	return r;
}

void
kr_ia_store(int *p, int v)
{
	asm volatile ("st %1,%0" : "=m" (*p) : "r" (v) : "memory");
}

int
kr_ia_cc(int a, int b)
{
	int r;

	asm volatile ("subcc %1,%2,%0" : "=r" (r) : "r" (a), "r" (b) : "cc");
	return r;
}
