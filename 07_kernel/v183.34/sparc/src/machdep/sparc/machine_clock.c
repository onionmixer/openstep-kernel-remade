/*
 * machine_clock.c -- SPARC system clock, calendar and event counter
 * (OPENSTEP 4.2 SPARC kernel): text [0xf0097744, 0xf0097cdc), __const
 * [0xf00f4fc8, 0xf00f4ff8), __bss [0xf0131468, 0xf0131498).
 *
 * Authored for this project (D024, D237; plans 1002 and 1003; D340,
 * D341): the layout follows 07_kernel/src/machdep/i386/machine_clock.c
 * (this project); the function bodies are written from the original
 * SPARC bytes.  hardclock_init() is the one assignment of the Darwin 0.1
 * machine_clock.c function of the same name, written from the bytes.
 * The entry at 0xf0097ab4 has no symbol in the original; it is the file
 * static system_time_stamp() here.  File, structure, field, static and
 * variable names and the file place are provisional.
 */

#import <mach/mach_types.h>
#import <mach/vm_param.h>
#import <sys/param.h>
#import <sys/types.h>
#import <sys/errno.h>
#import <sys/time.h>
#import <sys/kernel.h>
#import <kern/thread.h>
#import <kern/time_stamp.h>
#import <kernserv/clock_timer.h>
#import <kernserv/ns_timer.h>
#import <kernserv/sparc/spl.h>

/*
 * machine_clock -- the SPARC system clock and timer: text [0xf0097744,
 * 0xf0097cdc), __const [0xf00f4fc8, +48), __bss [0xf0131468, +48).
 */

#define	USEC_PER_TICK	10000
#define	PSR_PS		0x40		/* previous supervisor */
#define	PSR_PIL		0xf00		/* interrupt level */

/* the system counter registers (the original reads 0xfeff9000 + 0x4004) */
struct mc_counters {
	unsigned int	mc_cpu[0x1000];		/* 0x0000 */
	unsigned int	mc_limit;		/* 0x4000 */
	unsigned int	mc_counter;		/* 0x4004 */
};
#define	MC_COUNTERS	((volatile struct mc_counters *)0xfeff9000)

/* attributes of a clock or timer (the original's 16-byte records) */
struct mc_attributes {
	ns_time_t	max_value;
	ns_time_t	resolution;
};

static const struct mc_attributes clock_attrs[] = {
	{ 0xffffffffffffffffULL, 10000000 },	/* System */
	{ 0xffffffffffffffffULL, 1000000000 },	/* Calendar */
};

static const struct mc_attributes timer_attrs = {
	0xffffffffffffffffULL, 10000000
};

static ns_time_t	boot_time;		/* +0 */
static ns_time_t	reserved_time;		/* +8: not referenced */
static ns_time_t	system_time;		/* +16: usec at the last tick */
static ns_time_t	last_stamp;		/* +24 */
static ns_time_t	timer_deadline;		/* +32 */
static void		(*timer_expire)();	/* +40 */
static boolean_t	hardclock_enabled;	/* +44 */

extern void		clock_interrupt();
extern void		hardclock();
extern void		usec_delay();
extern void		setcpudelay();
extern void		startrtclock();
extern struct timeval	get_tod(void);
extern void		set_tod();

ns_time_t		clock_value(clock_type_t);
static inline void	system_time_stamp(ns_time_t *);

void
sparc_hardclock(int pc, int ps)
{
	system_time += USEC_PER_TICK;
	if (hardclock_enabled) {
		clock_interrupt(tick, (ps & PSR_PS) == 0, (ps & PSR_PIL) == 0);
		hardclock(pc, ps);
	}
	if (timer_expire && timer_deadline != 0 &&
	    timer_deadline <= clock_value(System)) {
		timer_deadline = 0;
		(*timer_expire)(0, 0, 0);
	}
}

void
hardclock_init(void)
{
	hardclock_enabled = TRUE;
}

void
statclock_init(void)
{
}

void
us_spin(int usec)
{
	usec_delay(usec);
}

void
us_spin_calibrate(void)
{
	setcpudelay();
}

void
clock_timer_init(void)
{
	int	s;

	system_time = 0;
	boot_time = 0;
	time = get_tod();
	time.tv_usec = 0;
	boot_time = timeval_to_ns_time(&time) - clock_value(System);
	s = splusclock();
	us_spin_calibrate();
	startrtclock();
	splx(s);
}

ns_time_t
clock_value(clock_type_t which)
{
	ns_time_t	now;

	system_time_stamp(&now);
	now *= 1000;
	switch (which) {
	case System:
		return (now);
	case Calendar:
		now += boot_time;
		return (now);
	default:
		return (0);
	}
}

void
set_clock(clock_type_t which, ns_time_t ns)
{
	int		s;
	struct timeval	tv;

	if (which == Calendar) {
		s = splusclock();
		boot_time = ns - clock_value(System);
		splx(s);
		ns_time_to_timeval(ns, &tv);
		set_tod(tv.tv_sec);
	}
}

const struct mc_attributes *
clock_attributes(clock_type_t which)
{
	switch (which) {
	case System:
		return (&clock_attrs[0]);
	case Calendar:
		return (&clock_attrs[1]);
	default:
		return (0);
	}
}

const struct mc_attributes *
timer_attributes(int which)
{
	if (which == 0)
		return (&timer_attrs);
	return (0);
}

void
set_timer_expire_func(int which, void (*expire)())
{
	if (timer_expire == 0)
		timer_expire = expire;
}

void
set_timer(int which, ns_time_t interval)
{
	if (which == 0)
		timer_deadline = clock_value(System) + interval;
}

/*
 * The system time now in usec: the time of the last tick plus the
 * counter (usec << 10; the top bit set when the limit was reached).
 */
static inline void
system_time_stamp(ns_time_t *tp)
{
	int		s;
	unsigned int	c;
	ns_time_t	now, d, t;

	s = splusclock();
	c = MC_COUNTERS->mc_counter;
	now = system_time;
	if ((int)c < 0) {
		now += USEC_PER_TICK;
		d = 1;
	} else
		d = c >> 10;
	t = now + d;
	if (last_stamp == t)
		t++;
	last_stamp = t;
	*tp = t;
	splx(s);
}

void
event_set_ts(struct tsval *tsp)
{
	ns_time_t	now;

	system_time_stamp(&now);
	tsp->high_val = now >> 32;
	tsp->low_val = now;
}

unsigned int
event_get(void)
{
	ns_time_t	now;

	system_time_stamp(&now);
	return ((unsigned int)now);
}
