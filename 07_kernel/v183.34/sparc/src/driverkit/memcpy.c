/*
 * memcpy.c - _IOCopyMemory for SPARC (plan 1076).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original 0xf00c625c-0xf00c62b0).  The text is nearly the same as Darwin
 * 0.1 driverkit-1/libDriver/ppc/memcpy.c (a byte copy that does not use
 * copyUnitSize); kept as project-authored under D027/D030, without
 * Darwin's notices (license judgement: D017).
 */

#import <driverkit/driverTypes.h>

void
_IOCopyMemory(char *src, char *dst, unsigned copyLen, unsigned copyUnitSize)
{
	unsigned i;

	if (src == NULL || dst == NULL || src == dst || copyLen == 0)
		return;

	for (i = 0; i < copyLen; ++i)
		dst[i] = src[i];
}
