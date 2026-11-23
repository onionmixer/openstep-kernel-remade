/*
 * dihelp.c -- the 64-bit integer helpers of the SPARC kernel (project-authored, plan 938, decisions D247, D249, D250).
 *
 * Written from the original SPARC mach_kernel bytes: the fourteen routines at [0xf000532c, 0xf0005ea4), in that order,
 * and the 256-byte leading-zero table at the start of __TEXT,__const (0xf00f4a98).  Each routine names the original
 * address it was written from.  The C names carry one underscore less than the assembler names (the NeXT compiler
 * adds one).  No other source text was used.
 */

typedef int dh_si;
typedef unsigned int dh_usi;
typedef long long dh_di;
typedef unsigned long long dh_udi;

struct dh_halves {
	dh_si hi;			/* big-endian: the high word first */
	dh_si lo;
};

typedef union {
	struct dh_halves h;
	dh_di v;
} dh_pair;

extern int ffs(int);

/* 0xf000532c: negate; the high word borrows when the low word is not zero */
dh_di
_negdi2(dh_di a)
{
	dh_pair r, x;

	x.v = a;
	r.h.lo = -x.h.lo;
	r.h.hi = -x.h.hi - ((dh_usi) r.h.lo > 0);
	return r.v;
}

/* 0xf0005354: the same words as the left shift below */
dh_di
_lshldi3(dh_di a, int n)
{
	dh_pair r, x;
	int rest;
	dh_usi over;

	if (n == 0)
		return a;
	x.v = a;
	rest = 32 - n;
	if (rest <= 0) {
		r.h.lo = 0;
		r.h.hi = (dh_usi) x.h.lo << -rest;
	} else {
		over = (dh_usi) x.h.lo >> rest;
		r.h.lo = (dh_usi) x.h.lo << n;
		r.h.hi = ((dh_usi) x.h.hi << n) | over;
	}
	return r.v;
}

/* 0xf00053a0: logical right shift */
dh_di
_lshrdi3(dh_di a, int n)
{
	dh_pair r, x;
	int rest;
	dh_usi over;

	if (n == 0)
		return a;
	x.v = a;
	rest = 32 - n;
	if (rest <= 0) {
		r.h.hi = 0;
		r.h.lo = (dh_usi) x.h.hi >> -rest;
	} else {
		over = (dh_usi) x.h.hi << rest;
		r.h.hi = (dh_usi) x.h.hi >> n;
		r.h.lo = ((dh_usi) x.h.lo >> n) | over;
	}
	return r.v;
}

/* 0xf00053ec: left shift */
dh_di
_ashldi3(dh_di a, int n)
{
	dh_pair r, x;
	int rest;
	dh_usi over;

	if (n == 0)
		return a;
	x.v = a;
	rest = 32 - n;
	if (rest <= 0) {
		r.h.lo = 0;
		r.h.hi = (dh_usi) x.h.lo << -rest;
	} else {
		over = (dh_usi) x.h.lo >> rest;
		r.h.lo = (dh_usi) x.h.lo << n;
		r.h.hi = ((dh_usi) x.h.hi << n) | over;
	}
	return r.v;
}

/* 0xf0005438: arithmetic right shift (sra; the high word fills with the sign) */
dh_di
_ashrdi3(dh_di a, int n)
{
	dh_pair r, x;
	int rest;
	dh_usi over;

	if (n == 0)
		return a;
	x.v = a;
	rest = 32 - n;
	if (rest <= 0) {
		r.h.hi = x.h.hi >> 31;
		r.h.lo = x.h.hi >> -rest;
	} else {
		over = (dh_usi) x.h.hi << rest;
		r.h.hi = x.h.hi >> n;
		r.h.lo = ((dh_usi) x.h.lo >> n) | over;
	}
	return r.v;
}

/* 0xf0005484: first set bit, low word first (two calls to _ffs), 32 added for the high word */
dh_di
_ffsdi2(dh_di a)
{
	dh_pair r, x;

	x.v = a;
	r.h.hi = 0;
	r.h.lo = ffs(x.h.lo);
	if (r.h.lo != 0)
		return r.v;
	r.h.lo = ffs(x.h.hi);
	if (r.h.lo != 0) {
		r.h.lo += 32;
		return r.v;
	}
	return r.v;
}

/*
 * The word-level steps used below, as the original code does them (no multiply or divide instruction: .umul, .udiv, .urem).
 * DH_MUL: the 64-bit product of two words from four 16-bit products (0xf00054ec-0xf000556c); the halves by % and / 0x10000
 *   (the original keeps the operand words in registers of their own, %l6 and %l7, before masking).
 * DH_DIV: two words by one normalized word, one 16-bit quotient digit at a time with up to two corrections (0xf000562c-0xf0005720).
 * DH_CLZ: leading zeros through the table (0xf00055b0-0xf000560c).
 * DH_SUB: two-word subtract with borrow (0xf0005a6c-0xf0005a78).
 */
#define DH_LO16(w)	((dh_usi) (w) & 0xffff)
#define DH_HI16(w)	((dh_usi) (w) >> 16)

#define DH_MUL(ph, pl, a, b)							\
	do {									\
		dh_usi m_al = (dh_usi) (a) % 0x10000, m_ah = (dh_usi) (a) / 0x10000;	\
		dh_usi m_bl = (dh_usi) (b) % 0x10000, m_bh = (dh_usi) (b) / 0x10000;	\
		dh_usi m_p0, m_p1, m_p2, m_p3;					\
										\
		m_p0 = m_al * m_bl;						\
		m_p1 = m_al * m_bh;						\
		m_p2 = m_ah * m_bl;						\
		m_p3 = m_ah * m_bh;						\
		m_p1 += DH_HI16(m_p0);						\
		m_p1 += m_p2;							\
		if (m_p1 < m_p2)						\
			m_p3 += 0x10000;					\
		(ph) = m_p3 + DH_HI16(m_p1);					\
		(pl) = (DH_LO16(m_p1) << 16) + DH_LO16(m_p0);			\
	} while (0)

#define DH_DIV(q, r, nh, nl, d)							\
	do {									\
		dh_usi v_dh = DH_HI16(d), v_dl = DH_LO16(d);			\
		dh_usi v_q1, v_q0, v_r1, v_r0, v_m;				\
										\
		v_r1 = (nh) % v_dh;						\
		v_q1 = (nh) / v_dh;						\
		v_m = v_q1 * v_dl;						\
		v_r1 = (v_r1 << 16) | DH_HI16(nl);				\
		if (v_r1 < v_m) {						\
			v_q1--, v_r1 += (d);					\
			if (v_r1 >= (d))					\
				if (v_r1 < v_m)					\
					v_q1--, v_r1 += (d);			\
		}								\
		v_r1 -= v_m;							\
		v_r0 = v_r1 % v_dh;						\
		v_q0 = v_r1 / v_dh;						\
		v_m = v_q0 * v_dl;						\
		v_r0 = (v_r0 << 16) | DH_LO16(nl);				\
		if (v_r0 < v_m) {						\
			v_q0--, v_r0 += (d);					\
			if (v_r0 >= (d))					\
				if (v_r0 < v_m)					\
					v_q0--, v_r0 += (d);			\
		}								\
		v_r0 -= v_m;							\
		(q) = (v_q1 << 16) | v_q0;					\
		(r) = v_r0;							\
	} while (0)

#define DH_CLZ(c, w)								\
	do {									\
		dh_usi z_w = (w);						\
		dh_usi z_s;							\
										\
		z_s = z_w < 0x10000 ? (z_w < 0x100 ? 0 : 8) : (z_w < 0x1000000 ? 16 : 24);	\
		(c) = 32 - (dh_clz[z_w >> z_s] + z_s);				\
	} while (0)

#define DH_SUB(dh, dl, ah, al, bh, bl)						\
	do {									\
		dh_usi s_l = (al) - (bl);					\
										\
		(dh) = (ah) - (bh) - (s_l > (al));				\
		(dl) = s_l;							\
	} while (0)

/* 0xf00f4a98: the bit length of each byte value (0, 1, 2, 2, 3 x 4, ..., 8 x 128) */
static const unsigned char dh_clz[256] = {
	0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4,
	5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5,
	6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6,
	6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6,
	7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
	7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
	7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
	7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
	8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8,
};

/* 0xf00054c4: product of the low words into a pair of its own (DH_MUL, 0xf00054c8-0xf0005560), copied to the result
   before the cross products (0xf0005564-0xf0005568), then the two cross products added to the high word (.umul x 2) */
dh_di
_muldi3(dh_di a, dh_di b)
{
	dh_pair r, x, y;

	x.v = a;
	y.v = b;
	{
		dh_pair p;

		DH_MUL(p.h.hi, p.h.lo, x.h.lo, y.h.lo);
		r.v = p.v;
	}
	r.h.hi += (dh_usi) x.h.lo * (dh_usi) y.h.hi + (dh_usi) x.h.hi * (dh_usi) y.h.lo;
	return r.v;
}

/*
 * 0xf0005598: unsigned divide with optional remainder.  Three cases as in the original branches:
 * divisor below 2^32 and greater than the high word (0xf00055b0), divisor below 2^32 otherwise (0xf000572c,
 * a zero divisor divides 1 by 0 to trap), divisor of two words (0xf00059d4).  The remainder is stored through
 * rem when it is not null (0xf00059bc, 0xf0005c78); the quotient leaves through r (fp-16), the remainder through t (fp-24).
 */
dh_udi
_udivmoddi4(dh_udi num, dh_udi den, dh_udi *rem)
{
	dh_pair r, x, y, t;
	dh_usi d0, d1, n0, n1, n2, q0, q1, sh, sb;

	x.v = num;
	y.v = den;
	d0 = y.h.lo;
	d1 = y.h.hi;
	n0 = x.h.lo;
	n1 = x.h.hi;

	if (d1 == 0) {
		if (d0 > n1) {
			DH_CLZ(sh, d0);
			if (sh != 0) {
				d0 = d0 << sh;
				n1 = (n1 << sh) | (n0 >> (32 - sh));
				n0 = n0 << sh;
			}
			DH_DIV(q0, n0, n1, n0, d0);
			q1 = 0;
		} else {
			if (d0 == 0)
				d0 = 1 / d0;
			DH_CLZ(sh, d0);
			if (sh == 0) {
				n1 -= d0;
				q1 = 1;
			} else {
				sb = 32 - sh;
				d0 = d0 << sh;
				n2 = n1 >> sb;
				n1 = (n1 << sh) | (n0 >> sb);
				n0 = n0 << sh;
				DH_DIV(q1, n1, n2, n1, d0);
			}
			DH_DIV(q0, n0, n1, n0, d0);
		}
		if (rem != 0) {
			t.h.lo = n0 >> sh;
			t.h.hi = 0;
			*rem = t.v;
		}
	} else {
		if (d1 > n1) {
			q0 = 0;
			q1 = 0;
			if (rem != 0) {
				t.h.lo = n0;
				t.h.hi = n1;
				*rem = t.v;
			}
		} else {
			DH_CLZ(sh, d1);
			if (sh == 0) {
				if (n1 > d1 || n0 >= d0) {
					q0 = 1;
					DH_SUB(n1, n0, n1, n0, d1, d0);
				} else
					q0 = 0;
				q1 = 0;
				if (rem != 0) {
					t.h.lo = n0;
					t.h.hi = n1;
					*rem = t.v;
				}
			} else {
				dh_usi m1, m0;

				sb = 32 - sh;
				d1 = (d1 << sh) | (d0 >> sb);
				d0 = d0 << sh;
				n2 = n1 >> sb;
				n1 = (n1 << sh) | (n0 >> sb);
				n0 = n0 << sh;
				DH_DIV(q0, n1, n2, n1, d1);
				DH_MUL(m1, m0, q0, d0);
				if (m1 > n1 || (m1 == n1 && m0 > n0)) {
					q0--;
					DH_SUB(m1, m0, m1, m0, d1, d0);
				}
				q1 = 0;
				if (rem != 0) {
					DH_SUB(n1, n0, n1, n0, m1, m0);
					t.h.lo = (n1 << sb) | (n0 >> sh);
					t.h.hi = n1 >> sh;
					*rem = t.v;
				}
			}
		}
	}
	r.h.lo = q0;
	r.h.hi = q1;
	return r.v;
}

/* 0xf0005cb8: signed divide; negate the negative operands (_negdi2), divide, negate back when the signs differed */
dh_di
_divdi3(dh_di a, dh_di b)
{
	int neg = 0;
	dh_pair x, y;
	dh_di q;

	x.v = a;
	y.v = b;
	if (x.h.hi < 0)
		neg = ~neg, x.v = _negdi2(x.v);
	if (y.h.hi < 0)
		neg = ~neg, y.v = _negdi2(y.v);
	q = _udivmoddi4(x.v, y.v, (dh_udi *) 0);
	if (neg)
		q = _negdi2(q);
	return q;
}

/* 0xf0005d40: signed remainder; the sign of the dividend only; the remainder through fp-16 */
dh_di
_moddi3(dh_di a, dh_di b)
{
	int neg = 0;
	dh_pair x, y;
	dh_di m;

	x.v = a;
	y.v = b;
	if (x.h.hi < 0)
		neg = ~neg, x.v = _negdi2(x.v);
	if (y.h.hi < 0)
		y.v = _negdi2(y.v);
	(void) _udivmoddi4(x.v, y.v, (dh_udi *) &m);
	if (neg)
		m = _negdi2(m);
	return m;
}

/* 0xf0005dc8: unsigned remainder through fp-16 */
dh_udi
_umoddi3(dh_udi a, dh_udi b)
{
	dh_udi m;

	(void) _udivmoddi4(a, b, &m);
	return m;
}

/* 0xf0005df0: unsigned quotient */
dh_udi
_udivdi3(dh_udi a, dh_udi b)
{
	return _udivmoddi4(a, b, (dh_udi *) 0);
}

/* 0xf0005e1c: signed compare, 0 below, 1 equal, 2 above; high words signed, low words unsigned */
int
_cmpdi2(dh_di a, dh_di b)
{
	dh_pair x, y;

	x.v = a;
	y.v = b;
	if (x.h.hi < y.h.hi)
		return 0;
	else if (x.h.hi > y.h.hi)
		return 2;
	if ((dh_usi) x.h.lo < (dh_usi) y.h.lo)
		return 0;
	else if ((dh_usi) x.h.lo > (dh_usi) y.h.lo)
		return 2;
	return 1;
}

/* 0xf0005e60: unsigned compare, the same results; both words unsigned */
int
_ucmpdi2(dh_di a, dh_di b)
{
	dh_pair x, y;

	x.v = a;
	y.v = b;
	if ((dh_usi) x.h.hi < (dh_usi) y.h.hi)
		return 0;
	else if ((dh_usi) x.h.hi > (dh_usi) y.h.hi)
		return 2;
	if ((dh_usi) x.h.lo < (dh_usi) y.h.lo)
		return 0;
	else if ((dh_usi) x.h.lo > (dh_usi) y.h.lo)
		return 2;
	return 1;
}
