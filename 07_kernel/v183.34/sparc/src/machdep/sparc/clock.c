/*
 * machdep/sparc/clock.c -- the level 10 and level 14 clocks and the time of
 * day chip.
 *
 * Authored for this project (D024, D237; plans 1025 and 1026; D363,
 * D364): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a5308, 0xf00a5b08),
 * __data [0xf01198d0, 0xf0119940).
 * The file name is that of the original sccsid string.  set_clk_mode()
 * returns no value but is declared int: of the forms tried, its caller
 * init_mon_clock() has the original bytes only with that declaration.
 * Structure, field, macro, static and variable names
 * are provisional.  The division of [0xf00a5308, 0xf00a6e5c) into
 * clock.c, async_fault.c and p4m35_memerr.c is the user choice (D364);
 * async_fault.c joined with p4m35_memerr.c gives the same bytes.
 */

#import <sys/time.h>
#import <kernserv/sparc/spl.h>

#define	NCPU		4		/* processors the counters have */

/*
 * The counters: one page per processor, then the system page.
 */
struct counter_regs {
	struct {
		unsigned int	limit;		/* 0x0 */
		unsigned int	counter;	/* 0x4 */
		unsigned int	pad[0x3fe];
	}		cpu[4];
	unsigned int	limit10;		/* 0x4000 */
	unsigned int	counter10;		/* 0x4004 */
	unsigned int	pad[2];
	unsigned int	config;			/* 0x4010 */
};
#define	COUNTER		((struct counter_regs *)0xfeff9000)

#define	CLK10		0x80000			/* the level 10 clock */
#define	CLK14		0x80			/* the level 14 clock */

/*
 * The time of day chip.
 */
struct todclk {
	unsigned char	control;		/* 0 */
	unsigned char	sec;			/* 1: BCD, as the others */
	unsigned char	min;			/* 2 */
	unsigned char	hour;			/* 3 */
	unsigned char	weekday;		/* 4 */
	unsigned char	day;			/* 5 */
	unsigned char	month;			/* 6 */
	unsigned char	year;			/* 7 */
};
#define	TODCLK		((struct todclk *)0xfefffff8)
#define	TOD_WRITE	0x80
#define	TOD_READ	0x40

#define	SECDAY		86400
#define	SECYR		(365 * SECDAY)

extern int	hz, small_4m;

extern void	panic();
extern void	pmap_change_prot();

extern int	set_clk_mode();

static char sccsid[] = "@(#)clock.c 2.19 93/06/25 SMI";

/*
 * Start the level 10 clock.
 */
void
startrtclock()
{
	if (hz != 100)
		panic("startrtclock");
	COUNTER->limit10 = ((1000000 / hz + 1) << 10) & 0x7ffffc00;
	set_clk_mode(CLK10, 0);
}

unsigned int	clk10_limit = 0;
unsigned int	clk14_config = 0;
int		clk_state = CLK10 | CLK14;	/* the clocks that run */
unsigned int	clk14_lim[NCPU];

static int	month_sec[12] = {
	31 * SECDAY, 28 * SECDAY, 31 * SECDAY, 30 * SECDAY,
	31 * SECDAY, 30 * SECDAY, 31 * SECDAY, 31 * SECDAY,
	30 * SECDAY, 31 * SECDAY, 30 * SECDAY, 31 * SECDAY
};

#define	YEARSEC(y)	((((y) & 3) == 0) ? SECYR + SECDAY : SECYR)
#define	MONTHSEC(m, y)	((((y) & 3) == 0 && (m) == 2) ? 29 * SECDAY : month_sec[(m) - 1])

/*
 * Turn the clocks in "on" on and the clocks in "off" off.
 */
int
set_clk_mode(on, off)
	register int	on, off;
{
	register int	i, j, ncpu, s;

	ncpu = NCPU;
	if (small_4m)
		ncpu = 1;
	s = spl7();
	on &= ~clk_state;
	off &= clk_state;
	clk_state ^= on ^ off;
	if (off & CLK10) {
		clk10_limit = COUNTER->limit10;
		COUNTER->limit10 = 0;
	}
	if (off & CLK14) {
		clk14_config = COUNTER->config;
		for (i = 0; i < ncpu; i++)
			clk14_lim[i] = COUNTER->cpu[i].limit;
		COUNTER->config = 15;
		for (i = 0; i < ncpu; i++) {
			COUNTER->cpu[i].counter = 0;
			COUNTER->cpu[i].limit = 0x42900000;
		}
	}
	for (j = 0; j < ncpu; j++)
		;
	if (on & CLK10)
		COUNTER->limit10 = clk10_limit;
	if (on & CLK14) {
		COUNTER->config = clk14_config;
		for (i = 0; i < ncpu; i++)
			COUNTER->cpu[i].limit = clk14_lim[i];
	}
	(void) splx(s);
}

#define	TOBCD(x)	((((x) / 10) << 4) + (x) % 10)
#define	FROMBCD(x)	(((x) & 0xf) + ((x) >> 4) * 10)

/*
 * Set the time of day chip.
 */
void
set_tod(tod)
	register int	tod;
{
	register unsigned short	sec, min, hour, weekday, day, month, year;
	register unsigned char	control;
	register int		s;

	s = spl6();
	year = 2;
	weekday = (tod / SECDAY + 2) % 7 + 1;
	while ((unsigned int)tod > YEARSEC(year)) {
		tod -= YEARSEC(year);
		year++;
	}
	month = 1;
	while (tod >= 0) {
		tod -= MONTHSEC(month, year);
		month++;
	}
	month--;
	tod += MONTHSEC(month, year);
	sec = tod % 60;
	tod /= 60;
	min = tod % 60;
	tod /= 60;
	hour = tod % 24;
	day = tod / 24 + 1;
	pmap_change_prot(TODCLK, 7);
	control = TODCLK->control | TOD_WRITE;
	TODCLK->control = control;
	TODCLK->sec = TOBCD(sec) & 0x7f;
	TODCLK->min = TOBCD(min) & 0x7f;
	TODCLK->hour = TOBCD(hour) & 0x3f;
	TODCLK->weekday = TOBCD(weekday) & 7;
	TODCLK->day = TOBCD(day) & 0x3f;
	TODCLK->month = TOBCD(month) & 0x1f;
	TODCLK->year = TOBCD(year);
	control &= ~TOD_WRITE;
	TODCLK->control = control;
	pmap_change_prot(TODCLK, 1);
	(void) splx(s);
}

/*
 * Read the time of day chip.
 */
struct timeval
get_tod()
{
	struct timeval		tv;
	struct todclk		now;
	register int		tod, month;
	register unsigned short	year;
	register unsigned char	control;

	tod = 0;
	pmap_change_prot(TODCLK, 7);
	control = TODCLK->control | TOD_READ;
	TODCLK->control = control;
	now.sec = FROMBCD(TODCLK->sec & 0x7f);
	now.min = FROMBCD(TODCLK->min & 0x7f);
	now.hour = FROMBCD(TODCLK->hour & 0x3f);
	now.weekday = TODCLK->weekday & 7;
	now.day = FROMBCD(TODCLK->day & 0x3f);
	now.month = FROMBCD(TODCLK->month & 0x1f);
	now.year = FROMBCD(TODCLK->year);
	control &= ~TOD_READ;
	TODCLK->control = control;
	pmap_change_prot(TODCLK, 1);

	if (now.month < 1 || now.month > 12 || now.day < 1 || now.day > 31 ||
	    now.min > 59 || now.sec > 59 || now.year < 2) {
		tv.tv_sec = 0;
		tv.tv_usec = 0;
		return (tv);
	}
	for (year = 2; year < now.year; year++)
		tod += YEARSEC(year);
	for (month = 1; month < now.month; month++)
		tod += MONTHSEC(month, year);
	tod += (now.day - 1) * SECDAY;
	tod += now.hour * 3600;
	tod += now.min * 60;
	tod += now.sec;
	if (tod < 0) {
		tv.tv_sec = 0;
		tv.tv_usec = 0;
	} else {
		tv.tv_sec = tod;
		tv.tv_usec = 0;
	}
	return (tv);
}
