/*
 * bsd/dev/machine/ev_private.h - kernel-private header (plan 303, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by libDriver objects that match the
 * original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/machine/ev_private.h; kept as project-authored under D030/D032, without
 * Darwin's notices (license judgement: D017).
 */

#ifndef _BSD_DEV_MACHINE_EV_PRIVATE_H_
#define _BSD_DEV_MACHINE_EV_PRIVATE_H_


#if defined (__ppc__)
#include "bsd/dev/ppc/ev_private.h"
#elif defined (__i386__)
#include "bsd/dev/i386/ev_private.h"
#elif defined (__sparc__)	/* plan 1058 */
#include "bsd/dev/sparc/ev_private.h"
#else
#error architecture not supported
#endif


#endif /* _BSD_DEV_MACHINE_EV_PRIVATE_H_ */
