/*
 * atou.c -- the value of a string of hexadecimal digits (OPENSTEP 4.2 SPARC
 * kernel): text [0xf00b0574, 0xf00b060c).
 *
 * Reconstructed for this project (D024, D237; plans 1034 and 1035; D372,
 * D373): written from the original SPARC bytes.  The bytes do not decide
 * the division into files: it also matches as one file with prom.c; two
 * files are the user choice (D373).  The file name is provisional.
 */

#import <sys/types.h>

/* the value of the hexadecimal digits at s */
u_int
atou(s)
	char *s;
{
	u_int val = 0;
	int digit;
	char c;

	while (*s) {
		c = *s;
		if (c >= '0' && c <= '9')
			digit = c - '0';
		else if (c >= 'a' && c <= 'f')
			digit = c - 'a' + 10;
		else if (c >= 'A' && c <= 'F')
			digit = c - 'A' + 10;
		else
			break;
		val = (val << 4) + digit;
		s++;
	}
	return (val);
}
