/*
 * machdep/sparc/kern_softint.c -- SPARC software-interrupt queue
 * (softcall, softint).
 *
 * plan 963 (authored, D024/D237): written from the original OPENSTEP 4.2
 * SPARC kernel text [0xf0099a4c, 0xf0099c0c) and its data
 * [0xf0117050, 0xf01170a3).  The sccsid string is the original data bytes;
 * the structure, field and static names are provisional (the original
 * keeps no local names).
 */

#import <sys/types.h>

static char sccsid[] = "@(#)kern_softint.c 1.10 91/06/28 Copyr 1985 Sun Micro";

int	limes_paranoia = 1;		/* data offset 56 */
static int softcall_first = 1;		/* data offset 60 (provisional name) */

struct softcall {
	int	(*sc_func)();		/* 0 */
	caddr_t	sc_arg;			/* 4 */
	struct softcall *sc_next;	/* 8 */
};

#define	NSOFTCALLS	50		/* 600 bytes of _softcalls */

struct softcall softcalls[NSOFTCALLS], *softhead, *softtail, *softfree;

void
softcall(func, arg)
	int (*func)();
	caddr_t arg;
{
	register struct softcall *sc;
	int s;

	s = spl6();
	if (softcall_first) {
		for (sc = softcalls; sc < &softcalls[NSOFTCALLS]; sc++) {
			sc->sc_next = softfree;
			softfree = sc;
		}
		softcall_first = 0;
	}
	for (sc = softhead; sc; sc = sc->sc_next)
		if (sc->sc_func == func && sc->sc_arg == arg)
			goto out;
	if ((sc = softfree) == 0)
		panic("too many softcalls");
	softfree = sc->sc_next;
	sc->sc_func = func;
	sc->sc_arg = arg;
	sc->sc_next = 0;
	if (softhead) {
		softtail->sc_next = sc;
		softtail = sc;
	} else {
		softhead = softtail = sc;
		siron();
	}
out:
	if (limes_paranoia)
		siron();
	(void) splx(s);
}

int
softint()
{
	register struct softcall *sc;
	register int (*func)();
	register caddr_t arg;
	int s;

	if (softhead == 0)
		return (0);
	s = spl6();
	while (sc = softhead) {
		func = sc->sc_func;
		arg = sc->sc_arg;
		softhead = sc->sc_next;
		sc->sc_next = softfree;
		softfree = sc;
		(void) splx(s);
		(*func)(arg);
		s = spl6();
	}
	(void) splx(s);
	return (1);
}
