/*
 * kern_machdep.c -- SPARC: written for this project from the original SPARC mach_kernel bytes (plan 949, D024, D237, D263);
 * project text, not recovered original source.
 */

#import <sys/types.h>
#import <mach/machine.h>

int
check_cpu_subtype(cpu_subtype_t cpu_subtype)
{
	return (cpu_subtype == CPU_SUBTYPE_SPARC_ALL);
}

int
grade_cpu_subtype(cpu_subtype_t cpu_subtype)
{
	return (cpu_subtype == CPU_SUBTYPE_SPARC_ALL);
}
