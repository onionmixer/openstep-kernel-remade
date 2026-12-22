/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 * 
 * "Portions Copyright (c) 1999 Apple Computer, Inc.  All Rights
 * Reserved.  This file contains Original Code and/or Modifications of
 * Original Code as defined in and that are subject to the Apple Public
 * Source License Version 1.0 (the 'License').  You may not use this file
 * except in compliance with the License.  Please obtain a copy of the
 * License at http://www.apple.com/publicsource and read it before using
 * this file.
 * 
 * The Original Code and all software distributed under the License are
 * distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License."
 * 
 * @APPLE_LICENSE_HEADER_END@
 */

/* 	Copyright (c) 1992 NeXT Computer, Inc.  All rights reserved. 
 *
 * km.m - kernel keyboard/monitor module, procedural interface.
 *
 * HISTORY
 * 21 Sep 92	Joe Pasqua
 *	Created i386 version based on m88k version.
 */
 
/*
 * Parts marked plan 326 follow NeXTMach mk-108.1 nextdev/km.c, whose notice is:
 *	@(#)km.c	1.0	10/12/87	(c) 1987 NeXT
 */
/*
 * Changed for the OPENSTEP 4.2 SPARC kernel from bsd/dev/i386/km.m of this
 * repository, as the bytes require (plan 1068, 0xf00bb6fc-0xf00bc2bc).
 */
#import <driverkit/IODevice.h>
#import <driverkit/generalFuncs.h>
#import <bsd/sys/param.h>
#import <bsd/sys/proc.h>
#import <bsd/sys/conf.h>
#import <sys/systm.h>
#import <bsd/sys/tty.h>
#import <bsd/sys/uio.h>
#import <bsd/sys/fcntl.h>		/* for kmopen */
#import <bsd/sys/errno.h>
#import <bsd/sys/msgbuf.h>
#import <bsd/dev/kmreg_com.h>
#import <kern/thread_call.h>
#import <kernserv/ns_timer.h>
#import <bsd/dev/sparc/kmDevice.h>
#import <bsd/dev/sparc/km.h>
#import <bsd/dev/sparc/BasicConsole.h>
#import <machdep/sparc/kernBootStruct.h>

#import <kern/assert.h>

/*
 * 'Global' variables, shared only by this file and conf.c.
 */
extern struct tty	*cons_tp;
/* plan 326: no km_tty[] in the original */

/*
 * 'Global' variables, shared only by this file and kmDevice.m.
 */
kmDevice *kmId;				// the kmDevice
IOConsoleInfo *basicConsole;
ScreenMode basicConsoleMode;
extern IOConsoleInfo *kmAlertConsole;
extern dev_t	kbddev;
extern struct tty	zs_tty[];

/*
 * The identity and the settings bytes of the NVRAM.
 */
struct nvram {
	unsigned char	pad0[0x16];
	unsigned char	format;			/* +0x16 */
	unsigned char	pad17[0x39];
	char		cols;			/* +0x50 */
	char		rows;			/* +0x51 */
};
#define	NVRAM	((volatile struct nvram *)0xfeffe000)
static int initialized;			// = 0

/*
 * Static functions.
 */
static void kmoutput(struct tty *tp);
extern void callout_dispatch();
extern int spl1(), spln();
static int kmstart(struct tty *tp);	/* plan 326: returns 0, as in the original */

void kminit();

/*
 * cdevsw interface to km driver.
 */
int 
kmopen(
	dev_t dev, 
	int flag,
	int devtype, 
	struct proc *pp)
{
	struct tty *tp = cons_tp;
	struct winsize *wp;
	struct ConsoleSize size;
	int ret;
	
#if notdef
	if (flag & (O_POPUP|O_ALERT))
	{
		/* ensure text console visible, in case someone does a late */
		/* open of /dev/console for alert purposes */
		bcTextMode();
	}
#endif

	if ( (ret = [kmId kmOpen:flag]) )
		return ret;

	/*
	 * This code lifted from 68k km.c.
	 */
	/* plan 326: the 4.2 (pre-termios) tty set-up, as in the original -- from NeXTMach https://github.com/johnsonjh/NeXTMach.git f6bdb9c3 mk-108.1/nextdev/km.c:262-273, with t_state = TS_CARR_ON only (D013, D037) */
	tp->t_addr = 0;
	tp->t_oproc = kmstart;
	tp->t_line = NTTYDISC;
	if ((tp->t_state & TS_ISOPEN) == 0) {
		ttychars(tp);
		tp->t_flags = EVENP | ODDP | ECHO | CRMOD |
			CRTBS | CTLECH | CRTERA | CRTKIL | PRTERA;
		tp->t_chars.tc_erase = (char) 0x7f;
		tp->t_ispeed = tp->t_ospeed = B9600;
		tp->t_state = TS_CARR_ON;
	} else if ((tp->t_state & TS_XCLUDE) && u.u_uid != 0)
		return EBUSY;

	ret = ((*linesw[tp->t_line].l_open)(dev, tp));

	if (ret == 0) {
		if (minor(dev) == 2)
			ret = kbdopen(kbddev, &zs_tty[minor(kbddev)]);
		if (ret == 0) {
			tp->t_winsize.ws_row = 0;
			tp->t_winsize.ws_col = 0;
			tp->t_winsize.ws_xpixel = 0;
			tp->t_winsize.ws_ypixel = 0;
			if (NVRAM->format == 0x13) {
				unsigned short n;

				n = NVRAM->cols;
				if (n < 10)
					n = 80;
				else if (n > 120)
					n = 120;
				tp->t_winsize.ws_col = n;
				n = NVRAM->rows;
				if (n < 10)
					n = 34;
				else if (n > 48)
					n = 48;
				tp->t_winsize.ws_row = n;
			}
		}
	}
	
	return ret;
}

int 
kmclose(
	dev_t dev, 
	int flag,
	int mode,
	struct proc *p)
{
	/*
	 * Note we don't close possible alert window here; we have to rely on
	 * user to do a KMIOCRESTORE.
	 */
	 
	struct tty *tp;

	tp = cons_tp;
	(*linesw[tp->t_line].l_close)(tp);	/* plan 326: 4.2 line-discipline interface */
	ttyclose(tp);
	return (0);
}

int 
kmread(
	dev_t dev, 
	struct uio *uio,
	int ioflag)
{
	register struct tty *tp;
 
	tp = cons_tp;
	return ((*linesw[tp->t_line].l_read)(tp, uio));	/* plan 326 */
}

int 
kmwrite(
	dev_t dev, 
	struct uio *uio,
	int ioflag)
{
	register struct tty *tp;
 
	tp = cons_tp;
	return ((*linesw[tp->t_line].l_write)(tp, uio));	/* plan 326 */
}

int 
kmioctl(
	dev_t dev, 
	int cmd, 
	caddr_t data, 
	int flag,
	struct proc *p)
{
	int error;
	struct tty *tp = cons_tp;
	struct ConsoleSize size;
	struct winsize *wp;
	
	switch (cmd) {
	    case KMIOCRESTORE:
		basicConsoleMode = SCM_TEXT;
		(*basicConsole->Init)(
		    basicConsole, SCM_TEXT, TRUE, TRUE, mach_title);
		return 0;
		
	    case KMIOCDRAWRECT:
	    {
		struct km_drawrect *rect = (struct km_drawrect *)data;
		int size;
		vm_offset_t bits;
		int rtn;

		size = (rect->width >> 2) * rect->height;
		if (size < 0)
			return 0;
		bits = (vm_offset_t)kalloc(size);
		if (bits == 0)
			return -1;
		if (copyin(rect->data.bits, (void *)bits, size)) {
			kfree(bits, size);
			return -1;
		}
		rect->data.bits = (void *)bits;
		rtn = [kmId drawRect:rect];
		kfree(bits, size);
		return rtn;
	    }
		
	    case KMIOCERASERECT:
	    	return [kmId eraseRect:(struct km_drawrect *)data];

	    case KMIOCDISABLCONS:
		return [kmId disableCons];
		
	    case KMIOCDUMPLOG:
	    	return [kmId dumpMsgBuf];
		
	    case KMIOCANIMCTL:
	    	return [kmId animationCtl:*(km_anim_ctl_t *)data];
		
	    case KMIOCSTATUS:
		return [kmId getStatus:(unsigned *)data];

	    case KMIOCSIZE:
		[kmId getScreenSize:&size];
		wp = (struct winsize *)data;
		wp->ws_row = size.rows;
		wp->ws_col = size.cols;
		wp->ws_xpixel = size.pixel_width;
		wp->ws_ypixel = size.pixel_height;
		return 0;
		
	    case TIOCSWINSZ:
		/* Prevent changing of console size --
		 * this ensures that login doesn't revert to the
		 * termcap-defined size
		 */
		return EINVAL;

	    /* plan 326: no termios cases in the original */
	    default:		
		error = (*linesw[tp->t_line].l_ioctl)(tp, cmd, data, flag);
		if (error >= 0) {
			return error;
		}
		error = ttioctl (tp, cmd, data, flag);
		if (error >= 0) {
			return error;
		}
		else {
			return ENOTTY;
		}
	}
}

/* plan 326: kmselect is in the original (0x197024) -- from NeXTMach https://github.com/johnsonjh/NeXTMach.git f6bdb9c3 mk-108.1/nextdev/km.c:310-318 (D013, D037) */
int
kmselect(
	dev_t dev,
	int rw)
{
	struct tty *tp;

	tp = cons_tp;
	return ((*linesw[tp->t_line].l_select)(tp, rw));
}

/*
 * this works early on, after console_init() but before autoconf (and thus
 * before we have a kmDevice).
 */
int 
kmputc(
	dev_t dev,
	int c)
{
	IOConsoleInfo *console;
	
	ASSERT(fbg != NULL);
	if(kmId) {
		/*
		 * After autoconfig, let kmDevice handle this.
		 */
		if (c == '\n') {
			[kmId kmPutc:'\r'];
		}
		return [kmId kmPutc:c];
	}
	
	console = kmAlertConsole ? kmAlertConsole : basicConsole;
	if (basicConsoleMode == SCM_GRAPHIC)
		return;		/* no value, as in the original */
	if(c == '\n') {
		(*console->PutC)(console, '\r');
	}
	(*console->PutC)(console, c);
	return 0;
}

int 
kmgetc(
	dev_t dev)
{
	/* found in bsd/dev/i386/cons.c */
	extern int cnputc();	/* plan 326: no prototype -- the original passes an int */
	int c;
	
	if(kmId == nil)
		c = prom_getchar();
	else
		c = [kmId kmGetc];
	if (c == '\r') {
		c = '\n';
	}
	cnputc(c);
	return c;
}

int 
kmgetc_silent(
	dev_t dev)
{
	int c;
	
	if(kmId == nil) {
		return 0;
	}
	c = [kmId kmGetc];
	if (c == '\r') {
		c = '\n';
	}
	return c;
}

/*
 * Callouts from linesw.
 */
 
#define KM_LOWAT_DELAY	((ns_time_t)1000)

static int	/* plan 326 */
kmstart(struct tty *tp)
{
	/* plan 326: the 4.2 start routine, as in the original -- from NeXTMach https://github.com/johnsonjh/NeXTMach.git f6bdb9c3 mk-108.1/nextdev/km.c:320-348 (D013, D037) */
	if (tp->t_state & (TS_TIMEOUT | TS_BUSY | TS_TTSTOP))
		goto out;
	if (tp->t_outq.c_cc == 0)
		goto out;
	tp->t_state |= TS_BUSY;
	if (tp->t_outq.c_cc > TTLOWAT(tp)) {
		/*
		 * Start immediately.
		 */
		callout_dispatch(CALLOUT_PRI_THREAD, kmoutput, tp);
	}
	else {
		/*
		 * Wait a bit...
		 */
		ns_timeout((func) kmoutput, tp, KM_LOWAT_DELAY,
				CALLOUT_PRI_THREAD);
	}
	return 0;
out:
	if (tp->t_outq.c_cc <= TTLOWAT(tp)) {
		if (tp->t_state & TS_ASLEEP) {
			tp->t_state &= ~TS_ASLEEP;
			wakeup((caddr_t) &tp->t_outq);
		}
		if (tp->t_wsel) {
			selwakeup(tp->t_wsel, tp->t_state & TS_WCOLL);
			selthreadclear(&tp->t_wsel);
			tp->t_state &= ~TS_WCOLL;
		}
	}
	return 0;
}

static void 
kmoutput(
	struct tty *tp)
{
	/* the whole queue is taken at once, at level 1, and sent afterwards */
	static char	buf[2048];
	char 		*cp;
	int 		cc = -1;
	int		total;
	int		s;
	extern int	ttrstrt();

	s = spl1();
	cp = buf;
	total = 0;
	while (tp->t_outq.c_cc > 0) {
		if (tp->t_flags & (RAW|LITOUT))
			cc = ndqb(&tp->t_outq, 0);
		else
			cc = ndqb(&tp->t_outq, 0200);
		if (cc == 0)
			break;
		if (total + cc > sizeof buf)
			break;
		(void) q_to_b(&tp->t_outq, cp, cc);
		cp += cc;
		total += cc;
	}
	spln(s);
	if (total > 0) {
		for (cp = buf; cp < &buf[total]; cp++) {
			[kmId kmPutc:(*cp & 0x7f)];
		}
	}
	s = spl1();
	if (cc == 0) {
		cc = getc(&tp->t_outq);
		timeout(ttrstrt, tp, cc & 0x7f);
		tp->t_state |= TS_TIMEOUT;
	} else if (tp->t_outq.c_cc > 0)
		callout_dispatch(CALLOUT_PRI_THREAD, kmoutput, tp);
	tp->t_state &= ~TS_BUSY;
	if (tp->t_outq.c_cc <= TTLOWAT(tp)) {
		if (tp->t_state & TS_ASLEEP) {
			tp->t_state &= ~TS_ASLEEP;
			wakeup((caddr_t) &tp->t_outq);
		}
		if (tp->t_wsel) {
			selwakeup(tp->t_wsel, tp->t_state & TS_WCOLL);
			tp->t_wsel = 0;
			tp->t_state &= ~TS_WCOLL;
		}
	}
	spln(s);
}

/*
 * Alert panel interface (which we'd like to do away with if at all 
 * possible).
 */
int 
kmpopup (
	const char *title, 
	int flag, 
	int width, 
	int height, 
	boolean_t allocmem)
{
	if (!initialized) {
	    kminit();
	}
	DoAlert(title, "");
	return 0;
}

int 
kmrestore()
{
	DoRestore();
	return 0;
}


/*
 * Write message to console; create an alert panel if no text-type window
 * currently exists. Caller must call alert_done() when finished.
 * The height and width arguments are not used; they are provided for 
 * compatibility with the 68k version of alert().
 */
int 
alert(
	int width, 
	int height, 
	const char *title, 
	const char *msg, 
	int p1, 
	int p2, 
	int p3, 
	int p4, 
	int p5, 
	int p6, 
	int p7, 
	int p8)
{
	char smsg[200];
	
	sprintf(smsg, msg,  p1, p2, p3, p4, p5, p6, p7, p8);
	DoAlert(title, smsg);
	return 0;
}

int 
alert_done()
{
	DoRestore();
	return 0;
}

/*
 * printf() a message to an an alert panel. Can be used any time after calling
 * alert(). This might go away before release, let's see..
 */
void 
aprint(	
	const char *msg, 
	int p1, 
	int p2, 
	int p3, 
	int p4, 
	int p5, 
	int p6, 
	int p7, 
	int p8)
{
 	char smsg[200];
	char *cp = smsg;
	
	ASSERT(kmId != nil);
	sprintf(smsg, msg,  p1, p2, p3, p4, p5, p6, p7, p8);
	while(cp) {
		kmputc(0, *cp++);
	}
}
 
/*
 * Dump message log.
 */
void kmdumplog()
{
	if (kmId != nil)
	    [kmId dumpMsgBuf];
}

/*
 * Initialize the console enough for printf's to work via kmputc. No 
 * text window will be created if booting in icon mode. Keyboard is 
 * not enabled. 
 */
 
void
kminit()
{
    KERNBOOTSTRUCT *kernbootstruct = KERNSTRUCT_ADDR;

    initialized = TRUE;

    basicConsole = BasicAllocateConsole();
    if (kernbootstruct->graphicsMode) {
	basicConsoleMode = SCM_GRAPHIC;
	(*basicConsole->Init)(
	    basicConsole, SCM_GRAPHIC, FALSE, FALSE, mach_title);
    } else {
	basicConsoleMode = SCM_TEXT;
	(*basicConsole->Init)(
	    basicConsole, SCM_TEXT, TRUE, TRUE, mach_title);
    }
}

void
kmDrawGraphicPanel(GraphicPanelType panelType)
{
    if (kmId != nil)
	[kmId drawGraphicPanel:panelType];
}

void
kmGraphicPanelString(char *str)
{
    if (kmId != nil)
	[kmId graphicPanelString:str];
}

/* end of km.m */
