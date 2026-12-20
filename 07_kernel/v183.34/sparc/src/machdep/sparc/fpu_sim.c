/*
 * fpu_sim.c -- the floating point simulator: unpacked arithmetic, the
 * floating point instructions, branches, loads and stores, and the packing
 * and unpacking of the formats (OPENSTEP 4.2 SPARC kernel): text
 * [0xf00ab068, 0xf00aed50), __data [0xf011c138, 0xf011c158).
 *
 * Authored for this project (D024, D237; plans 1038 to 1041; D376 to
 * D379): written from the original SPARC bytes; no function was found to
 * follow a reference text.  The SCCS text is the one the original has; no
 * instruction of these functions uses it, and that it belongs here is an
 * inference from the order of the data and the name in it.
 *
 * Kept as the original has them: after the first instruction fp_emulator()
 * tests bits 21 to 23 for 6 where the op2 field is bits 22 to 24, so a
 * floating point branch is done only as the first instruction of a call;
 * it writes the state register and goes on to the next pc also when a
 * floating point operate instruction traps; _fp_div() leaves the round bit
 * of the first operand when a rest that is not 0 is smaller than the
 * divisor; _fp_sqrt() changes the significand of a positive operand in
 * place; _fp_pack(), rounding to extended precision, corrects the exponent
 * of a very small number by another count than it shifts; the store of 0 as
 * the trap code in fsi_fpop() is never reached.
 *
 * fpu.c calls fpu_simulator() and fp_emulator() and describes the same
 * memory with other names: struct fsi_fpstate there is struct fsi_state
 * here (fs_addr there is fs_w7 here, the trap code, and fs_pc there is
 * fs_addr here), struct fpctx begins with struct fsi_fpctx, struct fsi_regs
 * is struct fsi_iregs.  One file is a choice, not something the
 * bytes decide; the file name and the structure, field, macro, static
 * and variable names are provisional; the thirteen static functions have
 * no symbol in the original.
 */

#import <sys/types.h>

/* rounding direction */
enum fsi_dir {
	FSI_NEAREST = 0, FSI_ZERO = 1, FSI_PLUS = 2, FSI_MINUS = 3
};

/* operand format, and the rounding precision */
enum fsi_fmt {
	FSI_INT = 0, FSI_SINGLE = 1, FSI_DOUBLE = 2, FSI_EXT = 3
};

/* class of an unpacked number */
enum fsi_class {
	FSI_ZEROS = 0, FSI_NUMBER = 1, FSI_INF = 2, FSI_QNAN = 4, FSI_SNAN = 5
};

/* exceptions (bit numbers) */
#define	FSI_INEXACT	0
#define	FSI_DIVZERO	1
#define	FSI_UNDER	2
#define	FSI_OVER	3
#define	FSI_INVALID	4

/* results */
#define	FSI_OK		0
#define	FSI_IEEE	1
#define	FSI_UNIMP	3
#define	FSI_ALIGN	5
#define	FSI_FAULT	6

/* condition codes */
enum fsi_cc {
	FSI_EQ = 0, FSI_LT = 1, FSI_GT = 2, FSI_UO = 3
};

/* the state of one simulated instruction (48 bytes) */
struct fsi_state {
	int	fs_trapmask;		/* 0: enabled exceptions */
	enum fsi_dir fs_dir;		/* 4 */
	enum fsi_fmt fs_prec;		/* 8 */
	int	fs_current;		/* 12: exceptions of this instruction */
	unsigned *fs_regs;		/* 16 */
	void	(*fs_read)();		/* 20 */
	void	(*fs_write)();		/* 24 */
	int	fs_w7;			/* 28 */
	int	fs_addr;		/* 32 */
	int	fs_w9;			/* 36 */
	int	fs_rw;			/* 40: 1 read, 2 write */
	int	fs_w11;			/* 44 */
};

/* an unpacked number (36 bytes) */
struct fsi_num {
	int	n_sign;			/* 0 */
	enum fsi_class n_class;		/* 4 */
	int	n_exp;			/* 8 */
	unsigned n_sig[4];		/* 12: one bit 16 in the first word */
	unsigned n_round;		/* 28 */
	unsigned n_sticky;		/* 32 */
};

/* the first words of the formats */
struct fsi_single {
	unsigned sign:1;
	unsigned exp:8;
	unsigned sig:23;
};

struct fsi_double {
	unsigned sign:1;
	unsigned exp:11;
	unsigned sig:20;
};

struct fsi_ext {
	unsigned sign:1;
	unsigned exp:15;
	unsigned sig:16;
};

/* an instruction */
union fsi_inst {
	struct {
		unsigned op:2;
		unsigned rd:5;
		unsigned op3:6;
		unsigned rs1:5;
		unsigned ibit:1;
		unsigned opf:6;
		unsigned prec:2;
		unsigned rs2:5;
	} f;
	int	w;
};

/* the state register */
struct fsi_fsr {
	unsigned rd:2;
	unsigned rp:2;
	unsigned tem:5;
	unsigned mid:11;
	unsigned fcc:2;
	unsigned aexc:5;
	unsigned cexc:5;
};

/* the registers in memory */
struct fsi_fpctx {
	unsigned fp_regs[32];		/* 0 */
	struct fsi_fsr fp_fsr;		/* 128 */
};

/* the integer registers of a trap frame */
struct fsi_iregs {
	int	r_psr;			/* 0 */
	int	r_pc;			/* 4 */
	int	r_npc;			/* 8 */
	int	r_y;			/* 12 */
	int	r_g[7];			/* 16 */
	int	r_o[8];			/* 44 */
};

#define	FSI_PAIR(n)	((n) & 0xfffe)
#define	FSI_QUAD(n)	((n) & 0xfffc)

extern int	fuword();
extern int	fubyte();
extern int	suword();

void	_fp_pack();
void	_fp_unpack();
void	unpacksingle();
void	unpackdouble();
void	fpu_normalize();
void	fpu_rightshift();
void	fpu_set_exception();
void	fpu_error_nan();
unsigned	fpu_add3wc();
unsigned	fpu_sub3wc();
unsigned	fpu_neg2wc();
int	fpu_cmpli();
void	_fp_pack_word();
void	_fp_unpack_word();
void	_fp_read_vfreg();
void	_fp_write_vfreg();
int	_fp_read_word();
int	_fp_write_word();
int	read_iureg();
void	_fp_mul();
int	_fp_iu_simulator();
extern void	_fp_read_pfreg();
extern void	_fp_write_pfreg();

static char sccsid[] = "@(#)div.c 1.11 92/07/21 SMI";

/*
 * Add two numbers of the same sign.
 */
static void
fsi_addmag(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	struct fsi_num *pt;
	unsigned c;

	if ((int)px->n_class < (int)py->n_class) {
		pt = py;
		py = px;
		px = pt;
	}
	switch (px->n_class) {
	default:
		if (py->n_class != FSI_ZEROS)
			break;
	case FSI_ZEROS:
	case FSI_INF:
	case FSI_QNAN:
	case FSI_SNAN:
		*pz = *px;
		return;
	}
	if (px->n_exp < py->n_exp) {
		pt = py;
		py = px;
		px = pt;
	}
	pz->n_class = px->n_class;
	pz->n_sign = px->n_sign;
	pz->n_exp = px->n_exp;
	pz->n_sticky = 0;
	pz->n_round = 0;
	if (px->n_exp != py->n_exp) {
		fpu_rightshift(py, pz->n_exp - py->n_exp);
		pz->n_round = py->n_round;
		pz->n_sticky = py->n_sticky;
	}
	c = fpu_add3wc(&pz->n_sig[3], px->n_sig[3], py->n_sig[3], 0);
	c = fpu_add3wc(&pz->n_sig[2], px->n_sig[2], py->n_sig[2], c);
	c = fpu_add3wc(&pz->n_sig[1], px->n_sig[1], py->n_sig[1], c);
	c = fpu_add3wc(&pz->n_sig[0], px->n_sig[0], py->n_sig[0], c);
	if (pz->n_sig[0] >= 0x20000) {
		fpu_rightshift(pz, 1);
		pz->n_exp++;
	}
}

/*
 * Add two numbers of different signs.
 */
static void
fsi_submag(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	struct fsi_num *pt;
	unsigned c, g, s, r, *z;

	if ((int)px->n_class < (int)py->n_class) {
		pt = py;
		py = px;
		px = pt;
	}
	*pz = *px;
	switch (pz->n_class) {
	case FSI_INF:
		if (py->n_class == FSI_INF) {
			fpu_error_nan(ps, pz);
			pz->n_class = FSI_QNAN;
		}
		return;
	case FSI_ZEROS:
		pz->n_sign = (ps->fs_dir == FSI_MINUS);
		return;
	case FSI_QNAN:
	case FSI_SNAN:
		return;
	}
	if (py->n_class == FSI_ZEROS)
		return;
	if (px->n_exp < py->n_exp) {
		pt = py;
		py = px;
		px = pt;
	}
	pz->n_class = px->n_class;
	pz->n_sign = px->n_sign;
	pz->n_exp = px->n_exp;
	pz->n_round = 0;
	pz->n_sticky = 0;
	z = pz->n_sig;
	if (px->n_exp == py->n_exp) {
		c = fpu_sub3wc(&pz->n_sig[3], px->n_sig[3], py->n_sig[3], 0);
		c = fpu_sub3wc(&pz->n_sig[2], px->n_sig[2], py->n_sig[2], c);
		c = fpu_sub3wc(&pz->n_sig[1], px->n_sig[1], py->n_sig[1], c);
		c = fpu_sub3wc(z, px->n_sig[0], py->n_sig[0], c);
		if ((pz->n_sig[0] | pz->n_sig[1] | pz->n_sig[2] | pz->n_sig[3]) == 0) {
			pz->n_sign = (ps->fs_dir == FSI_MINUS);
			pz->n_class = FSI_ZEROS;
			return;
		}
		if (pz->n_sig[0] >= 0x20000) {
			pz->n_sign = py->n_sign;
			c = fpu_neg2wc(&pz->n_sig[3], pz->n_sig[3], 0);
			c = fpu_neg2wc(&pz->n_sig[2], pz->n_sig[2], c);
			c = fpu_neg2wc(&pz->n_sig[1], pz->n_sig[1], c);
			c = fpu_neg2wc(z, pz->n_sig[0], c);
		}
		fpu_normalize(pz);
	} else {
		fpu_rightshift(py, pz->n_exp - py->n_exp - 1);
		g = py->n_round;
		s = py->n_sticky;
		fpu_rightshift(py, 1);
		r = py->n_round;
		if (s != 0)
			g = (g == 0);
		if ((g | s) != 0)
			r = (r == 0);
		c = (r | g | s) != 0;
		c = fpu_sub3wc(&pz->n_sig[3], px->n_sig[3], py->n_sig[3], c);
		c = fpu_sub3wc(&pz->n_sig[2], px->n_sig[2], py->n_sig[2], c);
		c = fpu_sub3wc(&pz->n_sig[1], px->n_sig[1], py->n_sig[1], c);
		c = fpu_sub3wc(z, px->n_sig[0], py->n_sig[0], c);
		if (pz->n_sig[0] >= 0x10000) {
			pz->n_sticky = g | s;
			pz->n_round = r;
		} else {
			pz->n_sticky = s;
			pz->n_round = g;
			pz->n_sig[0] = (pz->n_sig[0] << 1) | (pz->n_sig[1] >> 31);
			pz->n_sig[1] = (pz->n_sig[1] << 1) | (pz->n_sig[2] >> 31);
			pz->n_sig[2] = (pz->n_sig[2] << 1) | (pz->n_sig[3] >> 31);
			pz->n_sig[3] = (pz->n_sig[3] << 1) | r;
			pz->n_exp--;
			if (pz->n_sig[0] < 0x10000)
				fpu_normalize(pz);
		}
	}
}

void
_fp_add(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	if (px->n_sign == py->n_sign)
		fsi_addmag(ps, px, py, pz);
	else
		fsi_submag(ps, px, py, pz);
}

void
_fp_sub(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	if ((int)py->n_class < FSI_QNAN)
		py->n_sign = 1 - py->n_sign;
	if (px->n_sign == py->n_sign)
		fsi_addmag(ps, px, py, pz);
	else
		fsi_submag(ps, px, py, pz);
}

/*
 * Compare two numbers; a NaN is an exception if strict is set.
 */
enum fsi_cc
_fp_compare(ps, px, py, strict)
	struct fsi_state *ps;
	struct fsi_num *px, *py;
	int strict;
{
	enum fsi_cc cc;
	int n;

	if (px->n_class == FSI_QNAN || py->n_class == FSI_QNAN || px->n_class == FSI_SNAN || py->n_class == FSI_SNAN) {
		if (strict)
			fpu_set_exception(ps, FSI_INVALID);
		return (FSI_UO);
	}
	if (px->n_class == FSI_ZEROS && py->n_class == FSI_ZEROS)
		return (FSI_EQ);
	if (px->n_sign < py->n_sign)
		return (FSI_GT);
	if (px->n_sign > py->n_sign)
		return (FSI_LT);
	if ((int)px->n_class > (int)py->n_class)
		cc = FSI_GT;
	else if ((int)px->n_class < (int)py->n_class)
		cc = FSI_LT;
	else if (px->n_class == FSI_INF)
		cc = FSI_EQ;
	else if (px->n_exp > py->n_exp)
		cc = FSI_GT;
	else if (px->n_exp < py->n_exp)
		cc = FSI_LT;
	else {
		n = fpu_cmpli(px->n_sig, py->n_sig, 4);
		if (n > 0)
			cc = FSI_GT;
		else if (n < 0)
			cc = FSI_LT;
		else
			cc = FSI_EQ;
	}
	if (px->n_sign) {
		switch (cc) {
		case FSI_LT:
			return (FSI_GT);
		case FSI_GT:
			return (FSI_LT);
		}
	}
	return (cc);
}

/* shift four words left by one */
#define	FSI_SHL(x) {							\
	(x)[0] = ((x)[0] << 1) | (((x)[1] & 0x80000000) >> 31);		\
	(x)[1] = ((x)[1] << 1) | (((x)[2] & 0x80000000) >> 31);		\
	(x)[2] = ((x)[2] << 1) | (((x)[3] & 0x80000000) >> 31);		\
	(x)[3] = (x)[3] << 1;						\
}

void
_fp_div(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	unsigned r[4], *y, q, c;
	int i;

	*pz = *px;
	if ((int)py->n_class >= FSI_QNAN || (int)px->n_class >= FSI_QNAN) {
		if ((int)py->n_class > (int)px->n_class)
			*pz = *py;
		return;
	}
	pz->n_sign = px->n_sign ^ py->n_sign;
	switch (px->n_class) {
	case FSI_ZEROS:
	case FSI_INF:
		if (px->n_class == py->n_class) {
			fpu_error_nan(ps, pz);
			pz->n_class = FSI_QNAN;
		}
		return;
	case FSI_NUMBER:
		switch (py->n_class) {
		case FSI_ZEROS:
			fpu_set_exception(ps, FSI_DIVZERO);
			pz->n_class = FSI_INF;
			return;
		case FSI_INF:
			pz->n_class = FSI_ZEROS;
			return;
		}
		break;
	case FSI_QNAN:
	case FSI_SNAN:
		return;
	}
	r[0] = px->n_sig[0];
	r[1] = px->n_sig[1];
	r[2] = px->n_sig[2];
	r[3] = px->n_sig[3];
	y = py->n_sig;
	if (fpu_cmpli(r, y, 4) >= 0)
		pz->n_exp = px->n_exp - py->n_exp;
	else
		pz->n_exp = px->n_exp - py->n_exp - 1;
	q = 0;
	while (q < 0x10000) {
		q <<= 1;
		if (fpu_cmpli(r, y, 4) >= 0) {
			q++;
			c = fpu_sub3wc(&r[3], r[3], y[3], 0);
			c = fpu_sub3wc(&r[2], r[2], y[2], c);
			c = fpu_sub3wc(&r[1], r[1], y[1], c);
			c = fpu_sub3wc(&r[0], r[0], y[0], c);
		}
		FSI_SHL(r);
	}
	pz->n_sig[0] = q;
	q = 0;
	i = 32;
	while (i--) {
		q <<= 1;
		if (fpu_cmpli(r, y, 4) >= 0) {
			q++;
			c = fpu_sub3wc(&r[3], r[3], y[3], 0);
			c = fpu_sub3wc(&r[2], r[2], y[2], c);
			c = fpu_sub3wc(&r[1], r[1], y[1], c);
			c = fpu_sub3wc(&r[0], r[0], y[0], c);
		}
		FSI_SHL(r);
	}
	pz->n_sig[1] = q;
	q = 0;
	i = 32;
	while (i--) {
		q <<= 1;
		if (fpu_cmpli(r, y, 4) >= 0) {
			q++;
			c = fpu_sub3wc(&r[3], r[3], y[3], 0);
			c = fpu_sub3wc(&r[2], r[2], y[2], c);
			c = fpu_sub3wc(&r[1], r[1], y[1], c);
			c = fpu_sub3wc(&r[0], r[0], y[0], c);
		}
		FSI_SHL(r);
	}
	pz->n_sig[2] = q;
	q = 0;
	i = 32;
	while (i--) {
		q <<= 1;
		if (fpu_cmpli(r, y, 4) >= 0) {
			q++;
			c = fpu_sub3wc(&r[3], r[3], y[3], 0);
			c = fpu_sub3wc(&r[2], r[2], y[2], c);
			c = fpu_sub3wc(&r[1], r[1], y[1], c);
			c = fpu_sub3wc(&r[0], r[0], y[0], c);
		}
		FSI_SHL(r);
	}
	pz->n_sig[3] = q;
	if ((r[0] | r[1] | r[2] | r[3]) == 0) {
		pz->n_round = 0;
		pz->n_sticky = 0;
	} else {
		pz->n_sticky = 1;
		if (fpu_cmpli(r, y, 4) >= 0)
			pz->n_round = 1;
	}
}

/*
 * Square root; the significand of the operand is used up.
 */
void
_fp_sqrt(ps, px, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *pz;
{
	unsigned t[4], s[4], *x, q, bit, c;

	*pz = *px;
	switch (px->n_class) {
	case FSI_ZEROS:
	case FSI_QNAN:
	case FSI_SNAN:
		return;
	case FSI_INF:
		if (px->n_sign == 1) {
			fpu_error_nan(ps, pz);
			pz->n_class = FSI_QNAN;
		}
		return;
	case FSI_NUMBER:
		if (px->n_sign == 1) {
			fpu_error_nan(ps, pz);
			pz->n_class = FSI_QNAN;
			return;
		}
		break;
	}
	x = px->n_sig;
	if (px->n_exp & 1) {
		pz->n_exp = (px->n_exp - 1) / 2;
		px->n_sig[0] = (px->n_sig[0] << 1) | (px->n_sig[1] >> 31);
		px->n_sig[1] = (px->n_sig[1] << 1) | (px->n_sig[2] >> 31);
		px->n_sig[2] = (px->n_sig[2] << 1) | (px->n_sig[3] >> 31);
		px->n_sig[3] = px->n_sig[3] << 1;
	} else
		pz->n_exp = px->n_exp / 2;
	t[0] = t[1] = t[2] = t[3] = 0;
	s[0] = s[1] = s[2] = s[3] = 0;
	q = 0;
	bit = 0x10000;
	while (bit != 0) {
		t[0] = s[0] + bit;
		if (t[0] <= x[0]) {
			s[0] = t[0] + bit;
			x[0] -= t[0];
			q += bit;
		}
		FSI_SHL(x);
		bit >>= 1;
	}
	pz->n_sig[0] = q;
	q = 0;
	bit = 0x80000000;
	while (bit != 0) {
		t[1] = s[1] + bit;
		t[0] = s[0];
		if (fpu_cmpli(t, x, 2) <= 0) {
			c = fpu_add3wc(&s[1], t[1], bit, 0);
			c = fpu_add3wc(&s[0], t[0], 0, c);
			c = fpu_sub3wc(&x[1], x[1], t[1], 0);
			c = fpu_sub3wc(&x[0], x[0], t[0], c);
			q += bit;
		}
		FSI_SHL(x);
		bit >>= 1;
	}
	pz->n_sig[1] = q;
	q = 0;
	bit = 0x80000000;
	while (bit != 0) {
		t[2] = s[2] + bit;
		t[1] = s[1];
		t[0] = s[0];
		if (fpu_cmpli(t, x, 3) <= 0) {
			c = fpu_add3wc(&s[2], t[2], bit, 0);
			c = fpu_add3wc(&s[1], t[1], 0, c);
			c = fpu_add3wc(&s[0], t[0], 0, c);
			c = fpu_sub3wc(&x[2], x[2], t[2], 0);
			c = fpu_sub3wc(&x[1], x[1], t[1], c);
			c = fpu_sub3wc(&x[0], x[0], t[0], c);
			q += bit;
		}
		FSI_SHL(x);
		bit >>= 1;
	}
	pz->n_sig[2] = q;
	q = 0;
	bit = 0x80000000;
	while (bit != 0) {
		t[3] = s[3] + bit;
		t[2] = s[2];
		t[1] = s[1];
		t[0] = s[0];
		if (fpu_cmpli(t, x, 4) <= 0) {
			c = fpu_add3wc(&s[3], t[3], bit, 0);
			c = fpu_add3wc(&s[2], t[2], 0, c);
			c = fpu_add3wc(&s[1], t[1], 0, c);
			c = fpu_add3wc(&s[0], t[0], 0, c);
			c = fpu_sub3wc(&x[3], x[3], t[3], 0);
			c = fpu_sub3wc(&x[2], x[2], t[2], c);
			c = fpu_sub3wc(&x[1], x[1], t[1], c);
			c = fpu_sub3wc(&x[0], x[0], t[0], c);
			q += bit;
		}
		FSI_SHL(x);
		bit >>= 1;
	}
	pz->n_sig[3] = q;
	if ((x[0] | x[1] | x[2] | x[3]) == 0) {
		pz->n_round = 0;
		pz->n_sticky = 0;
	} else {
		pz->n_sticky = 1;
		if (fpu_cmpli(s, x, 4) < 0)
			pz->n_round = 1;
		else
			pz->n_round = 0;
	}
}

/*
 * Do one floating point operate instruction.
 */
static int
fsi_fpop(ps, inst, pfsr)
	struct fsi_state *ps;
	union fsi_inst inst;
	struct fsi_fsr *pfsr;
{
	struct fsi_num x, y, z;
	unsigned w;
	struct fsi_fsr fsr;
	unsigned rs1, rs2, rd;
	enum fsi_cc cc;
	int t;

	fsr = *pfsr;
	rs1 = inst.f.rs1;
	rd = inst.f.rd;
	rs2 = inst.f.rs2;
	ps->fs_current = 0;
	ps->fs_trapmask = fsr.tem;
	ps->fs_dir = fsr.rd;
	ps->fs_prec = fsr.rp;
	switch (inst.f.opf) {
	case 0:
		_fp_unpack_word(ps, &w, rs2);
		_fp_pack_word(ps, &w, rd);
		break;
	case 2:
		_fp_unpack_word(ps, &w, rs2);
		w &= 0x7fffffff;
		_fp_pack_word(ps, &w, rd);
		break;
	case 1:
		_fp_unpack_word(ps, &w, rs2);
		w ^= 0x80000000;
		_fp_pack_word(ps, &w, rd);
		break;
	case 16:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		_fp_add(ps, &x, &y, &z);
		_fp_pack(ps, &z, rd, inst.f.prec);
		break;
	case 17:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		_fp_sub(ps, &x, &y, &z);
		_fp_pack(ps, &z, rd, inst.f.prec);
		break;
	case 18:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		_fp_mul(ps, &x, &y, &z);
		_fp_pack(ps, &z, rd, inst.f.prec);
		break;
	case 26:
	case 27:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		_fp_mul(ps, &x, &y, &z);
		_fp_pack(ps, &z, rd, inst.f.prec + 1);
		break;
	case 19:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		_fp_div(ps, &x, &y, &z);
		_fp_pack(ps, &z, rd, inst.f.prec);
		break;
	case 20:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		cc = _fp_compare(ps, &x, &y, 0);
		if ((ps->fs_current & ps->fs_trapmask) == 0)
			fsr.fcc = cc;
		break;
	case 21:
		_fp_unpack(ps, &x, rs1, inst.f.prec);
		_fp_unpack(ps, &y, rs2, inst.f.prec);
		cc = _fp_compare(ps, &x, &y, 1);
		if ((ps->fs_current & ps->fs_trapmask) == 0)
			fsr.fcc = cc;
		break;
	case 10:
		_fp_unpack(ps, &x, rs2, inst.f.prec);
		_fp_sqrt(ps, &x, &z);
		_fp_pack(ps, &z, rd, inst.f.prec);
		break;
	case 52:
		_fp_unpack(ps, &x, rs2, inst.f.prec);
		ps->fs_dir = FSI_ZERO;
		_fp_pack(ps, &x, rd, FSI_INT);
		break;
	case 49:
		_fp_unpack(ps, &x, rs2, inst.f.prec);
		_fp_pack(ps, &x, rd, FSI_SINGLE);
		break;
	case 50:
		_fp_unpack(ps, &x, rs2, inst.f.prec);
		_fp_pack(ps, &x, rd, FSI_DOUBLE);
		break;
	case 51:
		_fp_unpack(ps, &x, rs2, inst.f.prec);
		_fp_pack(ps, &x, rd, FSI_EXT);
		break;
	default:
		return (FSI_UNIMP);
	}
	fsr.cexc = ps->fs_current;
	if (ps->fs_current != 0) {
		t = ps->fs_current & fsr.tem;
		if (t != 0) {
			if (t & (1 << FSI_INVALID))
				ps->fs_w7 = 1546;
			else if (t & (1 << FSI_OVER))
				ps->fs_w7 = 1547;
			else if (t & (1 << FSI_UNDER))
				ps->fs_w7 = 1545;
			else if (t & (1 << FSI_DIVZERO))
				ps->fs_w7 = 1544;
			else if (t & (1 << FSI_INEXACT))
				ps->fs_w7 = 1543;
			else
				ps->fs_w7 = 0;
			*pfsr = fsr;
			return (FSI_IEEE);
		}
		fsr.aexc |= ps->fs_current;
	}
	*pfsr = fsr;
	return (FSI_OK);
}

/*
 * Do an instruction of the floating point queue on the registers of the unit.
 */
int
fpu_simulator(ps, pc, pfsr, inst)
	struct fsi_state *ps;
	int pc;
	struct fsi_fsr *pfsr;
	int inst;
{
	union fsi_inst u;

	u.w = inst;
	ps->fs_addr = pc;
	ps->fs_read = _fp_read_pfreg;
	ps->fs_write = _fp_write_pfreg;
	return (fsi_fpop(ps, u, pfsr));
}

#define	FSI_IS_FPOP(i)	(((i) & 0xc0000000) == 0x80000000 &&		\
	(((i) & 0x1f80000) == 0x1a00000 || ((i) & 0x1f80000) == 0x1a80000))

/*
 * Do the instruction at pc, and the floating point instructions that follow it, on the registers in memory.
 */
int
fp_emulator(ps, pc, rp, win, fp)
	struct fsi_state *ps;
	int pc;
	struct fsi_iregs *rp;
	int *win;
	struct fsi_fpctx *fp;
{
	union fsi_inst inst;
	struct fsi_fsr fsr;
	int r;

	fsr = fp->fp_fsr;
	ps->fs_regs = fp->fp_regs;
	ps->fs_read = _fp_read_vfreg;
	ps->fs_write = _fp_write_vfreg;
	ps->fs_addr = pc;
	r = _fp_read_word(pc, &inst, ps);
	if (r != FSI_OK)
		return (r);
	if (FSI_IS_FPOP(inst.w)) {
		r = fsi_fpop(ps, inst, &fsr);
		fp->fp_fsr = fsr;
		rp->r_pc = rp->r_npc;
		rp->r_npc += 4;
	} else
		r = _fp_iu_simulator(ps, inst, rp, win, fp);
	goto next;
again:
	pc = rp->r_pc;
	ps->fs_addr = pc;
	r = _fp_read_word(pc, &inst, ps);
	if (r != FSI_OK)
		return (r);
	if (FSI_IS_FPOP(inst.w)) {
		r = fsi_fpop(ps, inst, &fsr);
		fp->fp_fsr = fsr;
		rp->r_pc = rp->r_npc;
		rp->r_npc += 4;
	} else if ((inst.w & 0xc1c00000) == 0xc1000000 || ((inst.w & 0xc0000000) == 0 && ((inst.w >> 21) & 7) == 6))
		r = _fp_iu_simulator(ps, inst, rp, win, fp);
	else
		return (r);
next:
	if (r == FSI_OK)
		goto again;
	return (r);
}

/*
 * Do a floating point branch.
 */
static int
fsi_fbranch(inst, rp, fp)
	union fsi_inst inst;
	struct fsi_iregs *rp;
	struct fsi_fpctx *fp;
{
	enum fsi_cc fcc;
	unsigned cond, annul;
	int taken, pc;

	fcc = fp->fp_fsr.fcc;
	cond = inst.f.rd & 0xf;
	annul = inst.f.rd & 0x10;
	switch (cond) {
	case 0:
		taken = 0;
		break;
	case 4:
		taken = (fcc == FSI_LT);
		break;
	case 6:
		taken = (fcc == FSI_GT);
		break;
	case 7:
		taken = (fcc == FSI_UO);
		break;
	case 9:
		taken = (fcc == FSI_EQ);
		break;
	case 2:
		taken = (fcc == FSI_LT) || (fcc == FSI_GT);
		break;
	case 3:
		taken = (fcc == FSI_UO) || (fcc == FSI_LT);
		break;
	case 5:
		taken = (fcc == FSI_UO) || (fcc == FSI_GT);
		break;
	case 10:
		taken = (fcc == FSI_UO) || (fcc == FSI_EQ);
		break;
	case 11:
		taken = (fcc == FSI_GT) || (fcc == FSI_EQ);
		break;
	case 13:
		taken = (fcc == FSI_LT) || (fcc == FSI_EQ);
		break;
	case 1:
		taken = (fcc != FSI_EQ);
		break;
	case 12:
		taken = (fcc != FSI_LT);
		break;
	case 14:
		taken = (fcc != FSI_GT);
		break;
	case 15:
		taken = (fcc != FSI_UO);
		break;
	case 8:
		taken = 1;
		break;
	}
	if (taken) {
		pc = rp->r_pc;
		if (annul && cond == 8) {
			rp->r_pc = pc + ((inst.w << 10) >> 8);
			rp->r_npc = rp->r_pc + 4;
		} else {
			rp->r_pc = rp->r_npc;
			rp->r_npc = pc + ((inst.w << 10) >> 8);
		}
	} else {
		if (annul) {
			rp->r_pc = rp->r_npc + 4;
			rp->r_npc += 8;
		} else {
			rp->r_pc = rp->r_npc;
			rp->r_npc += 4;
		}
	}
	return (FSI_OK);
}

/*
 * Do a floating point load or store.
 */
static int
fsi_fmem(ps, inst, rp, win, fp)
	struct fsi_state *ps;
	union fsi_inst inst;
	struct fsi_iregs *rp;
	int *win;
	struct fsi_fpctx *fp;
{
	int ea, off, w;
	unsigned rs1, rs2, rd;
	int r;

	rs1 = inst.f.rs1;
	rs2 = inst.f.rs2;
	rd = inst.f.rd;
	if (inst.f.ibit == 0) {
		r = read_iureg(rs1, rp, win, &ea, ps);
		if (r != FSI_OK)
			return (FSI_FAULT);
		r = read_iureg(rs2, rp, win, &off, ps);
		if (r != FSI_OK)
			return (FSI_FAULT);
		ea = ea + off;
	} else {
		ea = (inst.w << 19) >> 19;
		r = read_iureg(rs1, rp, win, &off, ps);
		if (r != FSI_OK)
			return (FSI_FAULT);
		ea = ea + off;
	}
	ps->fs_addr = ea;
	switch (inst.f.op3 & 7) {
	case 0:
		r = _fp_read_word(ea, &w, ps);
		if (r != FSI_OK)
			return (r);
		fp->fp_regs[rd] = w;
		break;
	case 1:
		r = _fp_read_word(ea, &w, ps);
		if (r != FSI_OK)
			return (r);
		*(int *)&fp->fp_fsr = w;
		break;
	case 3:
		if (ea & 7)
			return (FSI_ALIGN);
		r = _fp_read_word(ea, &w, ps);
		if (r != FSI_OK)
			return (r);
		fp->fp_regs[rd & 0x7e] = w;
		r = _fp_read_word(ea + 4, &w, ps);
		if (r != FSI_OK)
			return (r);
		fp->fp_regs[(rd & 0x7e) + 1] = w;
		break;
	case 4:
		w = fp->fp_regs[rd];
		r = _fp_write_word(ea, w, ps);
		if (r != FSI_OK)
			return (r);
		break;
	case 5:
		w = (*(int *)&fp->fp_fsr & ~0x301000) | 0xe0000;
		r = _fp_write_word(ea, w, ps);
		if (r != FSI_OK)
			return (r);
		break;
	case 7:
		if (ea & 7)
			return (FSI_ALIGN);
		w = fp->fp_regs[rd & 0x7e];
		r = _fp_write_word(ea, w, ps);
		if (r != FSI_OK)
			return (r);
		w = fp->fp_regs[(rd & 0x7e) + 1];
		r = _fp_write_word(ea + 4, w, ps);
		if (r != FSI_OK)
			return (r);
		break;
	default:
		ps->fs_addr = rp->r_pc;
		return (FSI_UNIMP);
	}
	rp->r_pc = rp->r_npc;
	rp->r_npc += 4;
	return (FSI_OK);
}

int
_fp_iu_simulator(ps, inst, rp, win, fp)
	struct fsi_state *ps;
	union fsi_inst inst;
	struct fsi_iregs *rp;
	int *win;
	struct fsi_fpctx *fp;
{
	switch (inst.f.op) {
	case 0:
		return (fsi_fbranch(inst, rp, fp));
	case 3:
		return (fsi_fmem(ps, inst, rp, win, fp));
	default:
		return (FSI_UNIMP);
	}
}

void
_fp_mul(ps, px, py, pz)
	struct fsi_state *ps;
	struct fsi_num *px, *py, *pz;
{
	struct fsi_num *pt;
	unsigned a[4], *x, y, bit, r, s, c;

	if ((int)px->n_class < (int)py->n_class) {
		pt = px;
		px = py;
		py = pt;
	}
	*pz = *px;
	if ((int)pz->n_class < FSI_QNAN)
		pz->n_sign = px->n_sign ^ py->n_sign;
	switch (px->n_class) {
	case FSI_ZEROS:
	case FSI_QNAN:
	case FSI_SNAN:
		return;
	case FSI_INF:
		if (py->n_class == FSI_ZEROS) {
			fpu_error_nan(ps, pz);
			pz->n_class = FSI_QNAN;
		}
		return;
	case FSI_NUMBER:
		if (py->n_class == FSI_ZEROS) {
			pz->n_class = FSI_ZEROS;
			return;
		}
		break;
	}
	a[0] = a[1] = a[2] = a[3] = 0;
	r = 0;
	s = 0;
	x = px->n_sig;

#define	FSI_STEP {							\
	s |= r;								\
	r = a[3] & 1;							\
	a[3] = (a[2] << 31) | (a[3] >> 1);				\
	a[2] = (a[1] << 31) | (a[2] >> 1);				\
	a[1] = (a[0] << 31) | (a[1] >> 1);				\
	a[0] = a[0] >> 1;						\
	if (bit & y) {							\
		c = fpu_add3wc(&a[3], a[3], x[3], 0);			\
		c = fpu_add3wc(&a[2], a[2], x[2], c);			\
		c = fpu_add3wc(&a[1], a[1], x[1], c);			\
		c = fpu_add3wc(&a[0], a[0], x[0], c);			\
	}								\
}

	y = py->n_sig[3];
	if (y != 0) {
		bit = 1;
		while (bit != 0) {
			FSI_STEP;
			bit <<= 1;
		}
	}
	y = py->n_sig[2];
	if (y != 0) {
		bit = 1;
		while (bit != 0) {
			FSI_STEP;
			bit <<= 1;
		}
	} else {
		s |= r | (a[3] & 0x7fffffff);
		r = a[3] >> 31;
		a[3] = a[2];
		a[2] = a[1];
		a[1] = a[0];
		a[0] = 0;
	}
	y = py->n_sig[1];
	if (y != 0) {
		bit = 1;
		while (bit != 0) {
			FSI_STEP;
			bit <<= 1;
		}
	} else {
		s |= r | (a[3] & 0x7fffffff);
		r = a[3] >> 31;
		a[3] = a[2];
		a[2] = a[1];
		a[1] = a[0];
		a[0] = 0;
	}
	y = py->n_sig[0];
	bit = 1;
	do {
		FSI_STEP;
		bit <<= 1;
	} while (bit <= y);
	if (a[0] >= 0x20000) {
		pz->n_exp = px->n_exp + py->n_exp + 1;
		pz->n_sticky = s | r;
		pz->n_round = a[3] & 1;
		pz->n_sig[3] = (a[2] << 31) | (a[3] >> 1);
		pz->n_sig[2] = (a[1] << 31) | (a[2] >> 1);
		pz->n_sig[1] = (a[0] << 31) | (a[1] >> 1);
		pz->n_sig[0] = a[0] >> 1;
	} else {
		pz->n_exp = px->n_exp + py->n_exp;
		pz->n_sticky = s;
		pz->n_round = r;
		pz->n_sig[3] = a[3];
		pz->n_sig[2] = a[2];
		pz->n_sig[1] = a[1];
		pz->n_sig[0] = a[0];
	}
}

/*
 * Does an overflow give infinity (1) or the largest number (0)?
 */
static int
fsi_toinf(ps, sign)
	struct fsi_state *ps;
	int sign;
{
	int r;

	switch (ps->fs_dir) {
	case FSI_NEAREST:
		r = 1;
		break;
	case FSI_ZERO:
		r = 0;
		break;
	case FSI_PLUS:
		r = sign == 0;
		break;
	case FSI_MINUS:
		r = sign;
		break;
	}
	return (r);
}

/*
 * Round to the last bit of the fourth significand word.
 */
static void
fsi_round(ps, pu)
	struct fsi_state *ps;
	struct fsi_num *pu;
{
	int inc;

	if ((pu->n_sticky | pu->n_round) == 0)
		return;
	fpu_set_exception(ps, FSI_INEXACT);
	switch (ps->fs_dir) {
	case FSI_NEAREST:
		inc = pu->n_round;
		break;
	case FSI_ZERO:
		inc = 0;
		break;
	case FSI_PLUS:
		inc = (pu->n_sign == 0);
		break;
	case FSI_MINUS:
		inc = (pu->n_sign != 0);
		break;
	}
	if (inc) {
		pu->n_sig[3]++;
		if (pu->n_sig[3] == 0) {
			pu->n_sig[2]++;
			if (pu->n_sig[2] == 0) {
				pu->n_sig[1]++;
				if (pu->n_sig[1] == 0) {
					pu->n_sig[0]++;
					if (pu->n_sig[0] == 0x20000) {
						pu->n_exp++;
						pu->n_sig[0] = 0x10000;
					}
				}
			}
		}
	}
	if (ps->fs_dir == FSI_NEAREST && pu->n_sticky == 0 && inc)
		pu->n_sig[3] &= ~1;
}

static void
fsi_packint(ps, pu, px)
	struct fsi_state *ps;
	struct fsi_num *pu;
	int *px;
{
	switch (pu->n_class) {
	case FSI_ZEROS:
		*px = 0;
		break;
	case FSI_NUMBER:
		if (pu->n_exp > 31)
			goto overflow;
		fpu_rightshift(pu, 112 - pu->n_exp);
		fsi_round(ps, pu);
		if (pu->n_sig[3] >= 0x80000000)
			if (pu->n_sign == 0 || pu->n_sig[3] > 0x80000000)
				goto overflow;
		*px = pu->n_sig[3];
		if (pu->n_sign != 0)
			*px = -*px;
		break;
	case FSI_INF:
	case FSI_QNAN:
	case FSI_SNAN:
overflow:
		if (pu->n_sign != 0)
			*px = 0x80000000;
		else
			*px = 0x7fffffff;
		ps->fs_current &= ~(1 << FSI_INEXACT);
		fpu_set_exception(ps, FSI_INVALID);
		break;
	}
}

static void
fsi_packsingle(ps, pu, px)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_single *px;
{
	px->sign = pu->n_sign;
	switch (pu->n_class) {
	case FSI_ZEROS:
		px->exp = 0;
		px->sig = 0;
		break;
	case FSI_INF:
infinity:
		px->exp = 0xff;
		px->sig = 0;
		break;
	case FSI_QNAN:
	case FSI_SNAN:
		fpu_rightshift(pu, 89);
		px->exp = 0xff;
		px->sig = 0x400000 | (0x3fffff & pu->n_sig[3]);
		break;
	case FSI_NUMBER:
		fpu_rightshift(pu, 89);
		pu->n_exp += 127;
		if (pu->n_exp <= 0) {
			px->exp = 0;
			fpu_rightshift(pu, 1 - pu->n_exp);
			fsi_round(ps, pu);
			if (pu->n_sig[3] == 0x800000) {
				px->exp = 1;
				px->sig = 0;
				fpu_set_exception(ps, FSI_INEXACT);
			} else
				px->sig = pu->n_sig[3];
			if (ps->fs_current & (1 << FSI_INEXACT))
				fpu_set_exception(ps, FSI_UNDER);
			if (ps->fs_trapmask & (1 << FSI_UNDER)) {
				fpu_set_exception(ps, FSI_UNDER);
				ps->fs_current &= ~(1 << FSI_INEXACT);
			}
			break;
		}
		fsi_round(ps, pu);
		if (pu->n_sig[3] == 0x1000000) {
			pu->n_sig[3] = 0x800000;
			pu->n_exp++;
		}
		if (pu->n_exp >= 0xff) {
			fpu_set_exception(ps, FSI_OVER);
			fpu_set_exception(ps, FSI_INEXACT);
			if (ps->fs_trapmask & (1 << FSI_OVER))
				ps->fs_current &= ~(1 << FSI_INEXACT);
			if (fsi_toinf(ps, pu->n_sign))
				goto infinity;
			px->exp = 0xfe;
			px->sig = 0x7fffff;
			break;
		}
		px->exp = pu->n_exp;
		px->sig = pu->n_sig[3];
	}
}

static void
fsi_packdouble(ps, pu, px, py)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_double *px;
	unsigned *py;
{
	px->sign = pu->n_sign;
	switch (pu->n_class) {
	case FSI_ZEROS:
		px->exp = 0;
		px->sig = 0;
		*py = 0;
		break;
	case FSI_INF:
infinity:
		px->exp = 0x7ff;
		px->sig = 0;
		*py = 0;
		break;
	case FSI_QNAN:
	case FSI_SNAN:
		fpu_rightshift(pu, 60);
		px->exp = 0x7ff;
		px->sig = 0x80000 | (0x7ffff & pu->n_sig[2]);
		*py = pu->n_sig[3];
		break;
	case FSI_NUMBER:
		fpu_rightshift(pu, 60);
		pu->n_exp += 1023;
		if (pu->n_exp <= 0) {
			px->exp = 0;
			fpu_rightshift(pu, 1 - pu->n_exp);
			fsi_round(ps, pu);
			if (pu->n_sig[2] == 0x100000) {
				px->exp = 1;
				px->sig = 0;
				*py = 0;
				fpu_set_exception(ps, FSI_INEXACT);
			} else {
				px->exp = 0;
				px->sig = pu->n_sig[2];
				*py = pu->n_sig[3];
			}
			if (ps->fs_current & (1 << FSI_INEXACT))
				fpu_set_exception(ps, FSI_UNDER);
			if (ps->fs_trapmask & (1 << FSI_UNDER)) {
				fpu_set_exception(ps, FSI_UNDER);
				ps->fs_current &= ~(1 << FSI_INEXACT);
			}
			break;
		}
		fsi_round(ps, pu);
		if (pu->n_sig[2] == 0x200000) {
			pu->n_sig[2] = 0x100000;
			pu->n_exp++;
		}
		if (pu->n_exp >= 0x7ff) {
			fpu_set_exception(ps, FSI_OVER);
			fpu_set_exception(ps, FSI_INEXACT);
			if (ps->fs_trapmask & (1 << FSI_OVER))
				ps->fs_current &= ~(1 << FSI_INEXACT);
			if (fsi_toinf(ps, pu->n_sign))
				goto infinity;
			px->exp = 0x7fe;
			px->sig = 0xfffff;
			*py = 0xffffffff;
			break;
		}
		px->exp = pu->n_exp;
		px->sig = pu->n_sig[2];
		*py = pu->n_sig[3];
		break;
	}
}

static void
fsi_packext(ps, pu, px, py, pz, pw)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_ext *px;
	unsigned *py, *pz, *pw;
{
	px->sign = pu->n_sign;
	switch (pu->n_class) {
	case FSI_ZEROS:
		px->exp = 0;
		px->sig = 0;
		*pz = 0;
		*py = 0;
		*pw = 0;
		break;
	case FSI_INF:
infinity:
		px->exp = 0x7fff;
		px->sig = 0;
		*pz = 0;
		*py = 0;
		*pw = 0;
		break;
	case FSI_QNAN:
	case FSI_SNAN:
		px->exp = 0x7fff;
		px->sig = 0x8000 | pu->n_sig[0];
		*py = pu->n_sig[1];
		*pz = pu->n_sig[2];
		*pw = pu->n_sig[3];
		break;
	case FSI_NUMBER:
		pu->n_exp += 0x3fff;
		if (pu->n_exp <= 0) {
			fpu_rightshift(pu, 1 - pu->n_exp);
			fsi_round(ps, pu);
			if (pu->n_sig[0] < 0x10000)
				px->exp = 0;
			else {
				px->exp = 1;
				fpu_set_exception(ps, FSI_INEXACT);
			}
			if (ps->fs_current & (1 << FSI_INEXACT))
				fpu_set_exception(ps, FSI_UNDER);
			if (ps->fs_trapmask & (1 << FSI_UNDER)) {
				fpu_set_exception(ps, FSI_UNDER);
				ps->fs_current &= ~(1 << FSI_INEXACT);
			}
			px->sig = pu->n_sig[0];
			*py = pu->n_sig[1];
			*pz = pu->n_sig[2];
			*pw = pu->n_sig[3];
			break;
		}
		fsi_round(ps, pu);
		if (pu->n_exp >= 0x7fff) {
			fpu_set_exception(ps, FSI_OVER);
			fpu_set_exception(ps, FSI_INEXACT);
			if (ps->fs_trapmask & (1 << FSI_OVER))
				ps->fs_current &= ~(1 << FSI_INEXACT);
			if (fsi_toinf(ps, pu->n_sign))
				goto infinity;
			px->exp = 0x7ffe;
			px->sig = 0xffff;
			*py = 0xffffffff;
			*pz = 0xffffffff;
			*pw = 0xffffffff;
			break;
		}
		px->exp = pu->n_exp;
		px->sig = pu->n_sig[0];
		*py = pu->n_sig[1];
		*pz = pu->n_sig[2];
		*pw = pu->n_sig[3];
		break;
	}
}

/*
 * Pack a number and write it to the registers from n.
 */
void
_fp_pack(ps, pu, n, fmt)
	struct fsi_state *ps;
	struct fsi_num *pu;
	unsigned n;
	enum fsi_fmt fmt;
{
	switch (fmt) {
	case FSI_INT:
	    {
		int x;

		fsi_packint(ps, pu, &x);
		if (ps->fs_current & ps->fs_trapmask)
			return;
		(*ps->fs_write)(&x, n, ps);
		break;
	    }
	case FSI_SINGLE:
	    {
		struct fsi_single x;

		fsi_packsingle(ps, pu, &x);
		if (ps->fs_current & ps->fs_trapmask)
			return;
		(*ps->fs_write)(&x, n, ps);
		break;
	    }
	case FSI_DOUBLE:
	    {
		struct fsi_double x;
		unsigned y;

		fsi_packdouble(ps, pu, &x, &y);
		if (ps->fs_current & ps->fs_trapmask)
			return;
		(*ps->fs_write)(&x, FSI_PAIR(n), ps);
		(*ps->fs_write)(&y, FSI_PAIR(n) + 1, ps);
		break;
	    }
	case FSI_EXT:
	    {
		struct fsi_num u;
		struct fsi_ext x;
		unsigned y, z, w;
		int shift;

		switch (ps->fs_prec) {
		case FSI_SINGLE:
		    {
			struct fsi_single sx;

			fsi_packsingle(ps, pu, &sx);
			pu = &u;
			unpacksingle(ps, pu, sx);
			break;
		    }
		case FSI_DOUBLE:
		    {
			struct fsi_double dx;
			unsigned dy;

			fsi_packdouble(ps, pu, &dx, &dy);
			pu = &u;
			unpackdouble(ps, pu, dx, dy);
			break;
		    }
		case FSI_EXT:
			shift = pu->n_exp + 0x3fff;
			if (shift >= 0)
				shift = 49;
			else
				shift = 49 - shift;
			fpu_rightshift(pu, 49);
			fsi_round(ps, pu);
			pu->n_round = 0;
			pu->n_sticky = 0;
			pu->n_exp += shift;
			fpu_normalize(pu);
			break;
		}
		fsi_packext(ps, pu, &x, &y, &z, &w);
		if (ps->fs_current & ps->fs_trapmask)
			return;
		(*ps->fs_write)(&x, FSI_QUAD(n), ps);
		(*ps->fs_write)(&y, FSI_QUAD(n) + 1, ps);
		(*ps->fs_write)(&z, FSI_QUAD(n) + 2, ps);
		(*ps->fs_write)(&w, FSI_QUAD(n) + 3, ps);
		break;
	    }
	}
}

void
_fp_pack_word(ps, px, n)
	struct fsi_state *ps;
	unsigned *px;
	unsigned n;
{
	(*ps->fs_write)(px, n, ps);
}

static void
fsi_unpackint(pu, x)
	struct fsi_num *pu;
	int x;
{
	unsigned ux;

	pu->n_round = 0;
	pu->n_sticky = 0;
	if (x == 0) {
		pu->n_sign = 0;
		pu->n_class = FSI_ZEROS;
	} else {
		pu->n_sign = (unsigned)x >> 31;
		pu->n_class = FSI_NUMBER;
		pu->n_exp = 31;
		if (x < 0)
			ux = -x;
		else
			ux = x;
		pu->n_sig[0] = ux >> 15;
		pu->n_sig[1] = ux << 17;
		pu->n_sig[2] = 0;
		pu->n_sig[3] = 0;
		fpu_normalize(pu);
	}
}

void
unpacksingle(ps, pu, x)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_single x;
{
	unsigned sig;

	pu->n_round = 0;
	pu->n_sticky = 0;
	pu->n_sign = x.sign;
	pu->n_sig[1] = 0;
	pu->n_sig[2] = 0;
	pu->n_sig[3] = 0;
	sig = x.sig;
	if (x.exp == 0) {
		if (sig == 0) {
			pu->n_class = FSI_ZEROS;
		} else {
			pu->n_class = FSI_NUMBER;
			pu->n_exp = -133;
			pu->n_sig[0] = sig;
			fpu_normalize(pu);
		}
	} else if (x.exp == 0xff) {
		if (sig == 0) {
			pu->n_class = FSI_INF;
		} else {
			if (sig & 0x400000) {
				pu->n_class = FSI_QNAN;
			} else {
				pu->n_class = FSI_SNAN;
				fpu_set_exception(ps, FSI_INVALID);
			}
			pu->n_sig[0] = 0x18000 | (sig >> 7);
			pu->n_sig[1] = (sig & 0x7f) << 25;
		}
	} else {
		pu->n_exp = x.exp - 127;
		pu->n_class = FSI_NUMBER;
		pu->n_sig[0] = 0x10000 | (sig >> 7);
		pu->n_sig[1] = (sig & 0x7f) << 25;
	}
}

void
unpackdouble(ps, pu, x, y)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_double x;
	unsigned y;
{
	unsigned sig;

	pu->n_round = 0;
	pu->n_sticky = 0;
	pu->n_sign = x.sign;
	pu->n_sig[1] = y;
	pu->n_sig[2] = 0;
	pu->n_sig[3] = 0;
	sig = x.sig;
	if (x.exp == 0) {
		if (sig == 0 && y == 0) {
			pu->n_class = FSI_ZEROS;
		} else {
			pu->n_class = FSI_NUMBER;
			pu->n_exp = -1026;
			pu->n_sig[0] = sig;
			fpu_normalize(pu);
		}
	} else if (x.exp == 0x7ff) {
		if ((sig | y) == 0) {
			pu->n_class = FSI_INF;
		} else {
			if (sig & 0x80000) {
				pu->n_class = FSI_QNAN;
			} else {
				pu->n_class = FSI_SNAN;
				fpu_set_exception(ps, FSI_INVALID);
			}
			pu->n_sig[0] = 0x18000 | (sig >> 4);
			pu->n_sig[1] = ((sig & 0xf) << 28) | (y >> 4);
			pu->n_sig[2] = y << 28;
		}
	} else {
		pu->n_exp = x.exp - 1023;
		pu->n_class = FSI_NUMBER;
		pu->n_sig[0] = 0x10000 | (sig >> 4);
		pu->n_sig[1] = ((sig & 0xf) << 28) | (y >> 4);
		pu->n_sig[2] = y << 28;
	}
}

static void
fsi_unpackext(ps, pu, x, y, z, w)
	struct fsi_state *ps;
	struct fsi_num *pu;
	struct fsi_ext x;
	unsigned y, z, w;
{
	unsigned sig;

	pu->n_round = 0;
	pu->n_sticky = 0;
	pu->n_sign = x.sign;
	pu->n_class = FSI_NUMBER;
	pu->n_exp = x.exp - 0x3fff;
	sig = x.sig;
	pu->n_sig[0] = sig;
	if (x.exp != 0)
		pu->n_sig[0] |= 0x10000;
	pu->n_sig[1] = y;
	pu->n_sig[2] = z;
	pu->n_sig[3] = w;
	if (x.exp < 0x7fff) {
		if ((z | y | w | pu->n_sig[0]) == 0) {
			pu->n_class = FSI_ZEROS;
		} else if (x.exp == 0) {
			fpu_normalize(pu);
			pu->n_exp++;
		}
	} else if ((x.sig | z | y | w) == 0) {
		pu->n_class = FSI_INF;
	} else {
		if (sig & 0x8000) {
			pu->n_class = FSI_QNAN;
		} else {
			pu->n_class = FSI_SNAN;
			fpu_set_exception(ps, FSI_INVALID);
		}
		pu->n_sig[0] |= 0x8000;
	}
}

/*
 * Read the registers from n and unpack the number.
 */
void
_fp_unpack(ps, pu, n, fmt)
	struct fsi_state *ps;
	struct fsi_num *pu;
	unsigned n;
	int fmt;
{
	unsigned x, y, z, w;

	switch (fmt) {
	case FSI_INT:
		(*ps->fs_read)(&x, n, ps);
		fsi_unpackint(pu, x);
		break;
	case FSI_SINGLE:
		(*ps->fs_read)(&x, n, ps);
		unpacksingle(ps, pu, *(struct fsi_single *)&x);
		break;
	case FSI_DOUBLE:
		(*ps->fs_read)(&x, FSI_PAIR(n), ps);
		(*ps->fs_read)(&y, FSI_PAIR(n) + 1, ps);
		unpackdouble(ps, pu, *(struct fsi_double *)&x, y);
		break;
	case FSI_EXT:
		(*ps->fs_read)(&x, FSI_QUAD(n), ps);
		(*ps->fs_read)(&y, FSI_QUAD(n) + 1, ps);
		(*ps->fs_read)(&z, FSI_QUAD(n) + 2, ps);
		(*ps->fs_read)(&w, FSI_QUAD(n) + 3, ps);
		fsi_unpackext(ps, pu, *(struct fsi_ext *)&x, y, z, w);
		break;
	}
}

void
_fp_unpack_word(ps, px, n)
	struct fsi_state *ps;
	unsigned *px;
	unsigned n;
{
	(*ps->fs_read)(px, n, ps);
}

void
_fp_read_vfreg(px, n, ps)
	unsigned *px;
	unsigned n;
	struct fsi_state *ps;
{
	*px = ps->fs_regs[n];
}

void
_fp_write_vfreg(px, n, ps)
	unsigned *px;
	unsigned n;
	struct fsi_state *ps;
{
	ps->fs_regs[n] = *px;
}

/*
 * Bring the leading bit of the significand to bit 16 of the first word.
 */
void
fpu_normalize(pu)
	struct fsi_num *pu;
{
	unsigned s0, s1, s2, s3, t, mask;
	int n, m;

	s0 = pu->n_sig[0];
	s1 = pu->n_sig[1];
	s2 = pu->n_sig[2];
	s3 = pu->n_sig[3];
	if (pu->n_class != FSI_NUMBER)
		return;
	if ((s0 | s1 | s2 | s3) == 0) {
		pu->n_class = FSI_ZEROS;
		return;
	}
	while (s0 == 0) {
		s0 = s1;
		s1 = s2;
		s2 = s3;
		s3 = 0;
		pu->n_exp -= 32;
	}
	if (s0 >= 0x20000) {
		t = s0 >> 1;
		n = 1;
		while (t >= 0x20000) {
			t >>= 1;
			n++;
		}
		mask = (1 << n) - 1;
		m = 32 - n;
		s3 = ((s2 & mask) << m) | (s3 >> n);
		s2 = ((s1 & mask) << m) | (s2 >> n);
		s1 = ((s0 & mask) << m) | (s1 >> n);
		s0 = t;
		pu->n_exp += n;
	} else if (s0 < 0x10000) {
		t = s0 << 1;
		n = 1;
		while (t < 0x10000) {
			t <<= 1;
			n++;
		}
		m = 32 - n;
		mask = -1 << m;
		s0 = (s0 << n) | ((s1 & mask) >> m);
		s1 = (s1 << n) | ((s2 & mask) >> m);
		s2 = (s2 << n) | ((s3 & mask) >> m);
		s3 = s3 << n;
		pu->n_exp -= n;
	}
	pu->n_sig[0] = s0;
	pu->n_sig[1] = s1;
	pu->n_sig[2] = s2;
	pu->n_sig[3] = s3;
}

/*
 * Shift the significand right by n, keeping the round and sticky bits.
 */
void
fpu_rightshift(pu, n)
	struct fsi_num *pu;
	int n;
{
	unsigned s0, s1, s2, s3, mask;
	int m;

	if (n > 113) {
		if ((pu->n_sig[0] | pu->n_sig[1] | pu->n_sig[2] | pu->n_sig[3]) == 0) {
			pu->n_class = FSI_ZEROS;
		} else {
			pu->n_round = 0;
			pu->n_sticky = 1;
			pu->n_sig[3] = 0;
			pu->n_sig[2] = 0;
			pu->n_sig[1] = 0;
			pu->n_sig[0] = 0;
		}
		return;
	}
	while (n > 31) {
		pu->n_sticky |= pu->n_round | (pu->n_sig[3] & 0x7fffffff);
		pu->n_round = pu->n_sig[3] >> 31;
		pu->n_sig[3] = pu->n_sig[2];
		pu->n_sig[2] = pu->n_sig[1];
		pu->n_sig[1] = pu->n_sig[0];
		pu->n_sig[0] = 0;
		n -= 32;
	}
	if (n > 0) {
		s3 = pu->n_sig[3];
		mask = (1 << n) - 1;
		pu->n_sticky |= pu->n_round | (s3 & ((1 << (n - 1)) - 1));
		pu->n_round = (s3 & mask) >> (n - 1);
		m = 32 - n;
		s2 = pu->n_sig[2];
		pu->n_sig[3] = ((s2 & mask) << m) | (s3 >> n);
		s1 = pu->n_sig[1];
		pu->n_sig[2] = ((s1 & mask) << m) | (s2 >> n);
		s0 = pu->n_sig[0];
		pu->n_sig[1] = ((s0 & mask) << m) | (s1 >> n);
		pu->n_sig[0] = s0 >> n;
	}
}

void
fpu_set_exception(ps, n)
	struct fsi_state *ps;
	int n;
{
	ps->fs_current |= 1 << n;
}

void
fpu_error_nan(ps, pu)
	struct fsi_state *ps;
	struct fsi_num *pu;
{
	fpu_set_exception(ps, FSI_INVALID);
	pu->n_sign = 0;
	pu->n_sig[0] = 0x7fffffff;
	pu->n_sig[1] = 0xffffffff;
	pu->n_sig[2] = 0xffffffff;
	pu->n_sig[3] = 0xffffffff;
}

/*
 * Multiword helpers: *z = x + y + c, x - y - c, -x - c; the value is the carry or the borrow.
 */
unsigned
fpu_add3wc(z, x, y, c)
	unsigned *z, x, y, c;
{
	if (c == 0) {
		*z = x + y;
		return (*z < y);
	} else {
		*z = x + y + 1;
		return (*z <= y);
	}
}

unsigned
fpu_sub3wc(z, x, y, c)
	unsigned *z, x, y, c;
{
	if (c == 0) {
		*z = x - y;
		return (*z > x);
	} else {
		*z = x - y - 1;
		return (*z >= x);
	}
}

unsigned
fpu_neg2wc(z, x, c)
	unsigned *z, x, c;
{
	if (c == 0) {
		*z = -x;
		return (*z != 0);
	} else {
		*z = ~x;
		return (1);
	}
}

int
fpu_cmpli(x, y, n)
	unsigned *x, *y;
	int n;
{
	int i;

	for (i = 0; i < n; i++) {
		if (x[i] > y[i])
			return (1);
		if (x[i] < y[i])
			return (-1);
	}
	return (0);
}

int
_fp_read_word(addr, pv, ps)
	unsigned addr;
	int *pv;
	struct fsi_state *ps;
{
	int w;

	if (addr & 3)
		return (FSI_ALIGN);
	w = fuword(addr);
	if (w == -1 && fubyte(addr) == -1) {
		ps->fs_addr = addr;
		ps->fs_rw = 1;
		return (FSI_FAULT);
	}
	*pv = w;
	return (FSI_OK);
}

int
_fp_write_word(addr, v, ps)
	unsigned addr;
	int v;
	struct fsi_state *ps;
{
	if (addr & 3)
		return (FSI_ALIGN);
	if (suword(addr, v) == -1) {
		ps->fs_addr = addr;
		ps->fs_rw = 2;
		return (FSI_FAULT);
	}
	return (FSI_OK);
}

/*
 * Read integer register n: from the trap frame, or from the register window in memory.
 */
int
read_iureg(n, rp, win, pv, ps)
	unsigned n;
	struct fsi_iregs *rp;
	int *win;
	int *pv;
	struct fsi_state *ps;
{
	int *p;

	if (n <= 15) {
		if (n == 0) {
			*pv = 0;
			return (FSI_OK);
		}
		if (n <= 7) {
			p = &rp->r_g[n - 1];
			*pv = *p;
			return (FSI_OK);
		}
		p = &rp->r_o[n - 8];
		*pv = *p;
		return (FSI_OK);
	}
	win += n - 16;
	if ((unsigned)win > 0xf0000000) {
		*pv = *win;
		return (FSI_OK);
	}
	return (_fp_read_word(win, pv, ps));
}
