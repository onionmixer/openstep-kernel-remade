/*	@(#)zs.c	1.0	08/12/87	(c) 1987 NeXT	*/

/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */

/*
 *  Zilog 8530 driver
 *  Author: Mike DeMoney, mike@next.com
 *  Copyright 1987, 1990.  NeXT Inc.  All rights reserved.
 */

/*	@(#)km.c	1.0	10/12/87	(c) 1987 NeXT	*/

/* 
 * Mach Operating System
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 */

/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)tty_pty.c	7.1 (Berkeley) 6/5/86
 */

/*
 * bsd/dev/sparc/zs_async.c -- the SPARC Zilog 8530 serial driver, the
 * asynchronous line protocol: open, close, read, write, select, ioctl,
 * the line parameters, output start and stop, modem control, the four
 * channel interrupts and the soft interrupt processing (provisional
 * file name).
 *
 * plans 973-974 (authored, D024/D237, D293-D294): written from the
 * original OPENSTEP 4.2 SPARC kernel text [0xf00b9654, 0xf00bac54) and
 * its data [0xf011facc, 0xf011fb0c).  The structure, field, macro and
 * static names are provisional (the original keeps no local names).
 *
 * The output low-water block of zsstart, the ioctl and modem-control
 * cases and the two bit converters have the form of NeXTMach mk-108.1
 * nextdev/zs.c, nextdev/km.c and bsd/tty_pty.c (the notices above are
 * from those files); whether that is common BSD tty driver text or the
 * form the bytes require is not decided (plans 1019-1020, D358).
 */

#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/kernel.h>
#import <sys/ioctl.h>
#import <sys/tty.h>
#import <sys/termios.h>
#import <sys/file.h>
#import <sys/conf.h>

/* one 8530 channel's registers (provisional) */
struct zscc_device {
	volatile u_char	zscc_control;	/* 0 */
	volatile u_char	zscc_pad;	/* 1 */
	volatile u_char	zscc_data;	/* 2 */
};

/* a line protocol's entry points (provisional; the six callbacks) */
struct zsops {
	int	(*zsop_attach)();	/* 0 */
	int	(*zsop_txint)();	/* 4 */
	int	(*zsop_xsint)();	/* 8 */
	int	(*zsop_rxint)();	/* 12 */
	int	(*zsop_srint)();	/* 16 */
	int	(*zsop_softint)();	/* 20 */
};

/* one channel (provisional; 64 bytes) */
struct zscom {
	int	(*zs_txint)();		/* 0 */
	int	(*zs_xsint)();		/* 4 */
	int	(*zs_rxint)();		/* 8 */
	int	(*zs_srint)();		/* 12 */
	struct zscc_device *zs_addr;	/* 16 */
	short	zs_unit;		/* 20 */
	short	zs_pad;			/* 22 */
	int	zs_priv;		/* 24 */
	struct zsops *zs_ops;		/* 28 */
	u_char	zs_wreg[16];		/* 32 */
	char	zs_flags;		/* 48: bit 0 = soft interrupt pending */
	int	zs_arg0;		/* 52 */
	int	zs_arg1;		/* 56 */
	int	zs_arg2;		/* 60 */
};

/* one asynchronous line (provisional; 284 bytes) */
struct zsaline {
	struct tty	*za_tty;	/* 0 */
	short		za_rcnt;	/* 4: characters since the last soft interrupt */
	short		za_break;	/* 6: break ends seen */
	short		za_overrun;	/* 8: receive ring or receiver overruns */
	short		za_ext;		/* 10: status interrupts seen */
	short		za_needsoft;	/* 12: soft processing wanted */
	u_char		za_rr0;		/* 14: the last read register 0 */
	u_char		za_ring[256];	/* 15: the receive ring */
	short		za_rput;	/* 272 */
	short		za_rget;	/* 274 */
	u_char		*za_optr;	/* 276: the output pointer */
	short		za_ocnt;	/* 280: characters left to send */
	short		za_ocnt0;	/* 282: characters taken from t_outq */
};

#define	NZSLINE		4
#define	ZSUNIT(dev)	((dev) & 0x1f)
#define	ZSOUTLINE(dev)	((dev) & 0x80)
#define	ZWRITE(n, v)	zszwrite(zs->zs_addr, n, zs->zs_wreg[n] = (v))
#define	ZSSETSOFT(zs)	{ \
	(zs)->zs_flags |= 1; \
	if (zssoftpend == 0) { \
		zssoftpend = 1; \
		setzssoft(); \
	} \
}

/* 8530 register bits (provisional names) */
#define	ZSWR0_RESET_STATUS	0x10
#define	ZSWR0_RESET_TXINT	0x28
#define	ZSWR0_RESET_ERRORS	0x30
#define	ZSRR0_TX_READY		0x04
#define	ZSRR0_CD		0x08
#define	ZSRR0_CTS		0x20
#define	ZSRR0_BREAK		0x80
#define	ZSRR1_ALL_SENT		0x01
#define	ZSRR1_DO		0x20
#define	ZSWR5_RTS		0x02
#define	ZSWR5_BREAK		0x10
#define	ZSWR5_DTR		0x80

/* zsmctl requests (provisional names) */
#define	DMSET		0
#define	DMBIS		1
#define	DMBIC		2
#define	DMGET		3

#define	TS_ZSOUT	0x40000000	/* open as the outgoing line (provisional) */

/* three no-op 'z' ioctls (provisional names) */
#define	ZSIOC0		_IOR('z', 0, int)
#define	ZSIOC1		_IOW('z', 1, int)
#define	ZSIOC2		_IOR('z', 2, int)

struct tty	zs_tty[NZSLINE];
struct zsaline	zsaline[NZSLINE];
char		zssoftCAR[NZSLINE];
int		zssoftpend;

extern dev_t	kbddev, rconsdev;
extern int	kbddevopen;
extern int	zszread();
extern void	zszwrite();
extern void	zsopinit();
extern int	setzssoft();
extern int	splzs(), spl5(), spl3(), spl0(), spln();
extern void	us_spin();
extern int	ttrstrt();
extern int	ndqb(), getc();
extern void	ndflush();
extern int	ttselect(), ttioctl();
extern void	ttyclose(), ttychars(), ttyflush();
extern void	timeout(), sleep(), wakeup(), selwakeup(), gsignal();
extern void	prom_enter_mon();
extern void	kbdreset(), kbdIntHandler(), msinput(), mstrynextbaudrate();

int	zsa_attach(), zsa_txint(), zsa_xsint(), zsa_rxint(), zsa_srint(), zsa_softint();
int	zsgetspeed(), zsparam(), zsstart(), zsstop(), zsmctl(), dmtozs(), zstodm();
int	zspoll(), zsa_process();

u_short	zs_speeds[16] = {
	0, 3070, 2046, 1394, 1144, 1022, 766, 510,
	254, 126, 83, 62, 30, 14, 6, 2
};

int	zsticks = 3;

struct zsops zsops_async = {
	zsa_attach,
	zsa_txint,
	zsa_xsint,
	zsa_rxint,
	zsa_srint,
	zsa_softint,
};

static int	zsfirst = 1;		/* the poll is not started yet (provisional name) */

int
zsa_attach(zs, speed)
	register struct zscom *zs;
	int speed;
{
	register struct tty *tp;

	zsaline[zs->zs_unit].za_tty = tp = &zs_tty[zs->zs_unit];
	tp->t_addr = (caddr_t)zs;
	tp->t_dev = zs->zs_unit;
}

int
zsgetspeed(dev)
	dev_t dev;
{
	register struct zscom *zs;
	register int uspeed, i;

	zs = (struct zscom *)zs_tty[ZSUNIT(dev)].t_addr;
	if (zs == 0)
		return (ENXIO);
	uspeed = zszread(zs->zs_addr, 12);
	uspeed |= zszread(zs->zs_addr, 13) << 8;
	for (i = 0; i < 16; i++)
		if (zs_speeds[i] == uspeed)
			return (i);
	return (B9600);
}

int
zsopen(dev, flag)
	dev_t dev;
	int flag;
{
	register struct tty *tp;
	register struct zscom *zs;
	register struct zsaline *za;
	register int unit;
	int s;

	unit = ZSUNIT(dev);
	tp = &zs_tty[unit];
	if (tp->t_addr == 0)
		return (ENXIO);
	tp->t_line = NTTYDISC;
	tp->t_oproc = zsstart;
	zs = (struct zscom *)tp->t_addr;
	za = &zsaline[ZSUNIT(tp->t_dev)];
	s = splzs();
	zs->zs_priv = (int)za;
	zsopinit(zs, &zsops_async);
	(void) spln(s);
	if (zsfirst) {
		zsfirst = 0;
		timeout(zspoll, (caddr_t)0, zsticks);
	}
	if (dev == kbddev && kbddevopen)
		return (0);
	if (dev == kbddev)
		za->za_rcnt = 20;
	s = spl5();
again:
	tp->t_state |= TS_WOPEN;
	if ((tp->t_state & TS_ISOPEN) == 0) {
		za->za_rput = 0;
		za->za_rget = 0;
		za->za_overrun = 0;
		ttychars(tp);
		tp->t_ospeed = tp->t_ispeed =
		    (dev == rconsdev || dev == kbddev) ? zsgetspeed(dev) : B9600;
		tp->t_flags = ANYP|CRMOD|ECHO;
		zsparam(tp);
	} else if ((tp->t_state & TS_XCLUDE) && u.u_uid != 0) {
		(void) spln(s);
		return (EBUSY);
	} else if (ZSOUTLINE(dev) && (tp->t_state & TS_ZSOUT) == 0) {
		(void) spln(s);
		return (ENXIO);
	}
	(void) zsmctl(tp, ZSWR5_DTR|ZSWR5_RTS, DMSET);
	if (ZSOUTLINE(dev))
		tp->t_state |= TS_ZSOUT|TS_CARR_ON;
	if (zssoftCAR[unit] || (zsmctl(tp, 0, DMGET) & ZSRR0_CD))
		tp->t_state |= TS_CARR_ON;
	if ((flag & FNDELAY) == 0 && ((tp->t_state & TS_CARR_ON) == 0 ||
	    ((tp->t_state & TS_ZSOUT) && !ZSOUTLINE(dev)))) {
		tp->t_state |= TS_WOPEN;
		sleep((caddr_t)&tp->t_state, TTIPRI);
		goto again;
	}
	(void) spln(s);
	return ((*linesw[tp->t_line].l_open)(dev, tp));
}

int
zsclose(dev, flag)
	dev_t dev;
	int flag;
{
	register struct tty *tp;
	register struct zscom *zs;

	if (dev == kbddev)
		return;
	(void) spl5();
	tp = &zs_tty[ZSUNIT(dev)];
	(*linesw[tp->t_line].l_close)(tp);
	tp->t_state &= ~TS_ZSOUT;
	zs = (struct zscom *)tp->t_addr;
	if (zs->zs_wreg[5] & ZSWR5_BREAK) {
		(void) splzs();
		ZWRITE(5, zs->zs_wreg[5] & ~ZSWR5_BREAK);
		(void) spl5();
	}
	if ((tp->t_state & (TS_HUPCLS|TS_WOPEN|TS_ISOPEN)) != TS_ISOPEN &&
	    dev != rconsdev && dev != kbddev) {
		(void) zsmctl(tp, 0, DMSET);
		sleep((caddr_t)&lbolt, TTOPRI);
	}
	ttyclose(tp);
	if ((tp->t_state & (TS_ISOPEN|TS_WOPEN)) == 0) {
		(void) splzs();
		ZWRITE(1, zs->zs_wreg[1] & ~0x10);
		(void) spl5();
	}
	wakeup((caddr_t)&tp->t_state);
	(void) spl0();
}

int
zsread(dev, uio)
	dev_t dev;
	struct uio *uio;
{
	register struct tty *tp = &zs_tty[ZSUNIT(dev)];

	(*linesw[tp->t_line].l_read)(tp, uio);
}

int
zswrite(dev, uio)
	dev_t dev;
	struct uio *uio;
{
	register struct tty *tp = &zs_tty[ZSUNIT(dev)];

	(*linesw[tp->t_line].l_write)(tp, uio);
}

int
zsselect(dev, rw)
	dev_t dev;
	int rw;
{
	return (ttselect(&zs_tty[ZSUNIT(dev)], rw));
}

int
zsioctl(dev, cmd, data, flag)
	dev_t dev;
	int cmd;
	caddr_t data;
	int flag;
{
	register struct tty *tp = &zs_tty[ZSUNIT(dev)];
	register struct zscom *zs = (struct zscom *)tp->t_addr;
	register int error;

	error = (*linesw[tp->t_line].l_ioctl)(tp, cmd, data, flag);
	if (error < 0)
		error = ttioctl(tp, cmd, data, flag);
	if (error >= 0) {
		switch (cmd) {
		case TIOCSETP:
		case TIOCSETN:
		case TIOCSETA:
		case TIOCSETAW:
		case TIOCSETAF:
		case TIOCLBIS:
		case TIOCLBIC:
		case TIOCLSET:
			zsparam(tp);
			break;
		}
		return (error);
	}
	switch (cmd) {
	case ZSIOC0:
	case ZSIOC1:
	case ZSIOC2:
		break;
	case TIOCSBRK:
		(void) splzs();
		ZWRITE(5, zs->zs_wreg[5] | ZSWR5_BREAK);
		(void) spl0();
		break;
	case TIOCCBRK:
		(void) splzs();
		ZWRITE(5, zs->zs_wreg[5] & ~ZSWR5_BREAK);
		(void) spl0();
		break;
	case TIOCSDTR:
		(void) zsmctl(tp, ZSWR5_DTR|ZSWR5_RTS, DMBIS);
		break;
	case TIOCCDTR:
		(void) zsmctl(tp, 0, DMSET);
		break;
	case TIOCMSET:
		(void) zsmctl(tp, dmtozs(*(int *)data), DMSET);
		break;
	case TIOCMBIS:
		(void) zsmctl(tp, dmtozs(*(int *)data), DMBIS);
		break;
	case TIOCMBIC:
		(void) zsmctl(tp, dmtozs(*(int *)data), DMBIC);
		break;
	case TIOCMGET:
		*(int *)data = zstodm(zsmctl(tp, 0, DMGET));
		break;
	default:
		return (ENOTTY);
	}
	return (0);
}

int
dmtozs(bits)
	register int bits;
{
	register int b = 0;

	if (bits & TIOCM_CAR)
		b |= ZSRR0_CD;
	if (bits & TIOCM_CTS)
		b |= ZSRR0_CTS;
	if (bits & TIOCM_RTS)
		b |= ZSWR5_RTS;
	if (bits & TIOCM_DTR)
		b |= ZSWR5_DTR;
	return (b);
}

int
zstodm(bits)
	register int bits;
{
	register int b = 0;

	if (bits & ZSRR0_CD)
		b |= TIOCM_CAR;
	if (bits & ZSRR0_CTS)
		b |= TIOCM_CTS;
	if (bits & ZSWR5_RTS)
		b |= TIOCM_RTS;
	if (bits & ZSWR5_DTR)
		b |= TIOCM_DTR;
	return (b);
}

int
zsparam(tp)
	register struct tty *tp;
{
	register struct zscom *zs = (struct zscom *)tp->t_addr;
	register int wr1, wr3, wr4, wr5;
	register int speed;
	register u_char c;
	int s;

	if (tp->t_dev == rconsdev && (tp->t_flags & ANYP) != ANYP)
		tp->t_flags |= ANYP;
	if (tp->t_ispeed == 0) {
		(void) zsmctl(tp, 0, DMSET);
		return;
	}
	wr1 = 0x13;
	wr3 = 0x01;
	wr4 = 0x40;
	wr5 = (zs->zs_wreg[5] & (ZSWR5_RTS|ZSWR5_DTR)) | 0x08;
	if (tp->t_ispeed == B134) {
		wr1 = 0x17;
		wr3 = 0x81;
		wr4 = 0x43;
		wr5 |= 0x40;
	} else if (tp->t_flags & (RAW|LITOUT)) {
		wr3 = 0xc1;
		wr5 |= 0x60;
	} else switch (tp->t_flags & ANYP) {
	case 0:
		wr3 = 0xc1;
		wr5 |= 0x60;
		break;
	case EVENP:
		wr1 = 0x17;
		wr3 = 0x41;
		wr4 = 0x43;
		wr5 |= 0x20;
		break;
	case ODDP:
		wr1 = 0x17;
		wr3 = 0x41;
		wr4 = 0x41;
		wr5 |= 0x20;
		break;
	case ANYP:
		wr3 = 0x41;
		wr4 = 0x43;
		wr5 |= 0x20;
		break;
	}
	if (tp->t_ispeed == B110)
		wr4 |= 0x0c;
	else if (tp->t_ispeed == B134)
		wr4 |= 0x08;
	else
		wr4 |= 0x04;
	speed = zs->zs_wreg[12] + (zs->zs_wreg[13] << 8);
	if (wr1 == zs->zs_wreg[1] && wr3 == zs->zs_wreg[3] &&
	    wr4 == zs->zs_wreg[4] && wr5 == zs->zs_wreg[5] &&
	    speed == zs_speeds[tp->t_ispeed & 0xf])
		return;
	tp->t_state |= TS_FLUSH;
	zsstop(tp, 0);
	speed = 1000;
	for (;;) {
		s = splzs();
		if ((zszread(zs->zs_addr, 1) & ZSRR1_ALL_SENT) || --speed <= 0)
			break;
		(void) spln(s);
		us_spin(100);
	}
	ZWRITE(3, 0);
	zs->zs_addr->zscc_control = ZSWR0_RESET_STATUS;
	zs->zs_addr->zscc_control = ZSWR0_RESET_ERRORS;
	c = zs->zs_addr->zscc_data;
	c = zs->zs_addr->zscc_data;
	c = zs->zs_addr->zscc_data;
	ZWRITE(1, wr1);
	ZWRITE(4, wr4);
	ZWRITE(3, wr3);
	ZWRITE(5, wr5);
	speed = zs_speeds[tp->t_ispeed & 0xf];
	ZWRITE(11, 0x50);
	ZWRITE(14, 2);
	ZWRITE(12, speed);
	ZWRITE(13, speed >> 8);
	ZWRITE(14, 3);
	(void) spln(s);
	tp->t_state &= ~TS_FLUSH;
	zsstart(tp);
}

int
zsstart(tp)
	register struct tty *tp;
{
	register struct zscom *zs = (struct zscom *)tp->t_addr;
	register struct zsaline *za = (struct zsaline *)zs->zs_priv;
	register int cc;
	int s;

	s = spl5();
	if (tp->t_state & (TS_TIMEOUT|TS_BUSY|TS_TTSTOP|TS_FLUSH))
		goto out;
	if (tp->t_outq.c_cc <= TTLOWAT(tp)) {
		if (tp->t_state & TS_ASLEEP) {
			tp->t_state &= ~TS_ASLEEP;
			wakeup((caddr_t)&tp->t_outq);
		}
		if (tp->t_wsel) {
			selwakeup(tp->t_wsel, tp->t_state & TS_WCOLL);
			tp->t_wsel = 0;
			tp->t_state &= ~TS_WCOLL;
		}
	}
	if (tp->t_outq.c_cc == 0)
		goto out;
	if (za->za_ocnt > 0) {
		tp->t_state |= TS_BUSY;
		goto out;
	}
	if ((tp->t_flags & (RAW|LITOUT)) == 0) {
		cc = ndqb(&tp->t_outq, 0200);
		if (cc == 0) {
			cc = getc(&tp->t_outq);
			timeout(ttrstrt, (caddr_t)tp, (cc & 0x7f) + 6);
			tp->t_state |= TS_TIMEOUT;
			goto out;
		}
	} else
		cc = ndqb(&tp->t_outq, 0);
	(void) splzs();
	za->za_optr = (u_char *)tp->t_outq.c_cf;
	za->za_ocnt0 = za->za_ocnt = cc;
	if (zs->zs_addr->zscc_control & ZSRR0_TX_READY) {
		zs->zs_addr->zscc_data = *za->za_optr++;
		za->za_ocnt--;
	}
	tp->t_state |= TS_BUSY;
out:
	(void) spln(s);
}

int
zsstop(tp, flag)
	register struct tty *tp;
	int flag;
{
	register struct zsaline *za;
	int s;

	za = (struct zsaline *)((struct zscom *)tp->t_addr)->zs_priv;
	s = splzs();
	if (tp->t_state & TS_BUSY) {
		if ((tp->t_state & TS_TTSTOP) == 0)
			za->za_ocnt0 = 0;
		else
			za->za_ocnt0 -= za->za_ocnt;
		za->za_ocnt = 0;
	}
	(void) spln(s);
}

int
zsmctl(tp, bits, how)
	struct tty *tp;
	int bits, how;
{
	register struct zscom *zs = (struct zscom *)tp->t_addr;
	register int mbits;
	int s;

	s = splzs();
	mbits = zs->zs_wreg[5] & (ZSWR5_RTS|ZSWR5_DTR);
	zs->zs_addr->zscc_control = ZSWR0_RESET_STATUS;
	us_spin(2);
	mbits |= zs->zs_addr->zscc_control & (ZSRR0_CD|ZSRR0_CTS);
	switch (how) {
	case DMSET:
		mbits = bits;
		break;
	case DMBIS:
		mbits |= bits;
		break;
	case DMBIC:
		mbits &= ~bits;
		break;
	case DMGET:
		(void) spln(s);
		return (mbits);
	}
	zs->zs_wreg[5] &= ~(ZSWR5_RTS|ZSWR5_DTR);
	ZWRITE(5, zs->zs_wreg[5] | (mbits & (ZSWR5_RTS|ZSWR5_DTR)));
	(void) spln(s);
	return (mbits);
}

int
zsa_txint(zs)
	register struct zscom *zs;
{
	register struct zsaline *za = (struct zsaline *)zs->zs_priv;
	register struct zscc_device *zsaddr = zs->zs_addr;

	if (za->za_ocnt > 0 && (zsaddr->zscc_control & ZSRR0_TX_READY)) {
		zsaddr->zscc_data = *za->za_optr++;
		za->za_ocnt--;
	} else {
		za->za_needsoft++;
		zsaddr->zscc_control = ZSWR0_RESET_TXINT;
		ZSSETSOFT(zs);
	}
}

int
zsa_xsint(zs)
	register struct zscom *zs;
{
	register struct zscc_device *zsaddr = zs->zs_addr;
	register struct zsaline *za = (struct zsaline *)zs->zs_priv;
	register struct tty *tp;
	register u_char s0, x;
	register int c;

	s0 = zsaddr->zscc_control;
	x = s0 ^ za->za_rr0;
	tp = za->za_tty;
	za->za_rr0 = s0;
	zsaddr->zscc_control = ZSWR0_RESET_STATUS;
	if ((x & ZSRR0_BREAK) && (s0 & ZSRR0_BREAK) == 0) {
		za->za_break++;
		c = zsaddr->zscc_data;
		zsaddr->zscc_control = ZSWR0_RESET_ERRORS;
		if (ZSUNIT(tp->t_dev) == 2)
			prom_enter_mon();
	}
	za->za_needsoft++;
	za->za_ext++;
	ZSSETSOFT(zs);
}

int
zsa_rxint(zs)
	register struct zscom *zs;
{
	register struct zscc_device *zsaddr = zs->zs_addr;
	register struct zsaline *za = (struct zsaline *)zs->zs_priv;
	register struct tty *tp;
	register u_char c;

	c = zsaddr->zscc_data;
	tp = za->za_tty;
	if (c == 0 && (za->za_rr0 & ZSRR0_BREAK))
		return;
	za->za_ring[za->za_rput++] = c;
	if (za->za_rput > 255)
		za->za_rput = 0;
	if (za->za_rput == za->za_rget)
		za->za_overrun++;
	za->za_needsoft++;
	if (ZSUNIT(tp->t_dev) == 3 || (c & 0x7f) == tp->t_stopc || ++za->za_rcnt > 20) {
		za->za_rcnt = 0;
		ZSSETSOFT(zs);
	}
}

int
zsa_srint(zs)
	register struct zscom *zs;
{
	register struct zscc_device *zsaddr = zs->zs_addr;
	register struct zsaline *za = (struct zsaline *)zs->zs_priv;
	register int s1, c;

	s1 = zszread(zsaddr, 1);
	c = zsaddr->zscc_data;
	zsaddr->zscc_control = ZSWR0_RESET_ERRORS;
	if (s1 & ZSRR1_DO) {
		za->za_overrun++;
		za->za_needsoft++;
		ZSSETSOFT(zs);
	}
}

int
zsa_softint(zs)
	register struct zscom *zs;
{
	if (zsa_process((struct zsaline *)zs->zs_priv))
		zspoll(1);
	return (0);
}

int
zspoll(arg)
	int arg;
{
	register struct zsaline *za;
	register short n;
	int s;

	do {
		n = 0;
		for (za = zsaline; za < &zsaline[NZSLINE]; za++) {
			if (za->za_needsoft) {
				za->za_needsoft = 0;
				s = spl3();
				if (zsa_process(za)) {
					za->za_needsoft++;
					n++;
				}
				(void) spln(s);
			}
		}
	} while (n);
	if (arg == 0)
		timeout(zspoll, (caddr_t)0, zsticks);
}

int
zsa_process(za)
	register struct zsaline *za;
{
	register struct tty *tp = za->za_tty;
	register struct zscc_device *zsaddr = ((struct zscom *)tp->t_addr)->zs_addr;
	register u_char c;
	register short n;

	if (za->za_ext) {
		za->za_ext = 0;
		if ((zsaddr->zscc_control & ZSRR0_CD) || zssoftCAR[ZSUNIT(tp->t_dev)] ||
		    (tp->t_state & TS_ZSOUT)) {
			if ((tp->t_state & TS_CARR_ON) == 0) {
				wakeup((caddr_t)&tp->t_state);
				tp->t_state |= TS_CARR_ON;
			}
		} else {
			if ((tp->t_state & TS_CARR_ON) && (tp->t_flags & NOHANG) == 0) {
				gsignal(tp->t_pgrp, SIGHUP);
				gsignal(tp->t_pgrp, SIGCONT);
				(void) zsmctl(tp, ZSWR5_DTR, DMBIC);
				ttyflush(tp, FREAD|FWRITE);
			}
			tp->t_state &= ~TS_CARR_ON;
		}
	}
	if (za->za_overrun) {
		za->za_overrun = 0;
		za->za_rput = 0;
		za->za_rget = 0;
	}
	if (za->za_break && (zsaddr->zscc_control & ZSRR0_BREAK) == 0) {
		za->za_break = 0;
		if (tp->t_dev == kbddev) {
			if (tp->t_dev == rconsdev)
				kbdreset(tp);
		} else if (ZSUNIT(tp->t_dev) == 3)
			mstrynextbaudrate(tp);
		else if (tp->t_state & TS_ISOPEN) {
			c = (tp->t_flags & RAW) ? 0 : tp->t_intrc;
			(*linesw[tp->t_line].l_rint)(c, tp);
		}
	}
	n = 0;
	do {
		if (za->za_rget != za->za_rput) {
			c = za->za_ring[za->za_rget++];
			if (za->za_rget > 255)
				za->za_rget = 0;
			if (tp->t_state & TS_ISOPEN) {
				if (ZSUNIT(tp->t_dev) == 3)
					msinput(c, tp);
				else if (ZSUNIT(tp->t_dev) == 2)
					kbdIntHandler(c, tp);
				else
					(*linesw[tp->t_line].l_rint)(c, tp);
			}
		}
		if (za->za_ocnt <= 0 && (tp->t_state & TS_BUSY)) {
			ndflush(&tp->t_outq, za->za_ocnt0);
			tp->t_state &= ~TS_BUSY;
			if (tp->t_line)
				(*linesw[tp->t_line].l_start)(tp);
			else
				zsstart(tp);
		}
	} while (za->za_rget != za->za_rput && ++n < 20);
	return (n >= 20);
}
