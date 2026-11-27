/*
 * in_cksum.c -- SPARC: written for this project from the original SPARC mach_kernel bytes (plans 949, 951, 952; D024, D237, D263, D265-D267);
 * project text, not recovered original source.
 */

#import <sys/param.h>
#import <sys/mbuf.h>

static char sccsid[] = "@(#)in_cksum.c 5.9 89/08/31 Copyr 1983 Sun Micro";	/* the SPARC original's __data string at 0xf01134e8 */

extern int ocsum();

in_cksum(m, len)
	register struct mbuf *m;
	register int len;
{
	register u_char *w;
	register int mlen;
	register int sum;
	register int n;
	register int k;
	u_short t;

	if (len <= m->m_len && (len & 1) == 0) {
		sum = ocsum(mtod(m, u_short *), len >> 1);
		return (~sum & 0xffff);
	}
	sum = 0;
	mlen = 0;
	for (;;) {
		w = mtod(m, u_char *);
		if (mlen == -1) {
			sum += *w++;
			len--;
			mlen = m->m_len - 1;
		} else
			mlen = m->m_len;
		m = m->m_next;
		if (len < mlen)
			mlen = len;
		len -= mlen;
		if (mlen > 0) {
			if (((int)w & 1) == 0) {
				sum += ocsum(w, mlen >> 1);	/* plans 951-952 (D265-D267) */
				k = (mlen >> 1) << 1;
				w += k;
				if (mlen & 1) {
					sum += *w << 8;
					mlen = -1;
				}
			} else {
				mlen--;
				n = mlen >> 1;
				sum += *w++ << 8;
				t = ocsum(w, n);
				swab((char *)&t, (char *)&t, 2);
				w += n << 1;
				sum += t;
				if (mlen & 1)
					sum += *w;
				else
					mlen = -1;
			}
		}
		if (len == 0)
			break;
		for (;;) {
			if (m == 0) {
				printf("cksum: out of data\n");
				goto done;
			}
			if (m->m_len)
				break;
			m = m->m_next;
		}
	}
done:
	sum = (sum & 0xffff) + (sum >> 16);
	sum = (sum & 0xffff) + (sum >> 16);
	return (~sum & 0xffff);
}
