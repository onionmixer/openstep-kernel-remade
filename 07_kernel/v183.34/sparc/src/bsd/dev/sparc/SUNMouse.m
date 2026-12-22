/*
 * SUNMouse.m (plan 1068): the SPARC form.
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "bsd/dev/sparc/SUNMouse.m", 0xf00c1fe8-0xf00c2e30).
 * The C functions and their names of fields and statics are written from the
 * bytes; the ObjC part is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PS2Mouse.m; kept as project-authored under D027/D030,
 * without Darwin's notices (license judgement: D017).
 */

// Notes:
// * To find things that need to be fixed, search for FIX, to find questions
//   to be resolved, search for ASK, to find stuff that still needs to be
//   done, search for TO DO.

#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/kernel.h>
#import <sys/syslog.h>
#import <sys/ioctl.h>
#import <sys/tty.h>
#import <sys/conf.h>
#import <sys/errno.h>

#define MACH_USER_API	1
#undef	KERNEL_PRIVATE

#import <machkit/NXLock.h>
#import <mach/mach_interface.h>
#import <driverkit/generalFuncs.h>
#import <driverkit/interruptMsg.h>
#import <bsd/dev/sparc/SUNMouse.h>
#import <bsd/dev/sparc/PCPointerDefs.h>
#import <driverkit/sparc/directDevice.h>
#import <driverkit/sparc/driverTypes.h>

#define	DEFAULTRES	200
#define	ZSVECTOR	0x16		/* the interrupt vector of the serial chip */
#define	ZSUNIT(dev)	((dev) & 0x7f)

/*
 * The ring of samples of one mouse and the state of its line (names
 * provisional).
 */
struct mouseinfo {
	char		mi_x;
	char		mi_y;
	char		mi_buttons;		/* 0 = pressed; 4 left, 1 right */
	int		mi_time[2];
};

struct mousebuf {
	short		mb_size;
	short		mb_off;
	struct mouseinfo mb_info[1];
};

struct ms_softc {
	struct mousebuf	*ms_buf;
	short		ms_bufbytes;
	short		ms_pad6;
	short		ms_readoff;
	short		ms_pad10[3];
	short		ms_f16;
	short		ms_f18;
	char		ms_f20;
};

struct msdata {
	struct ms_softc	msd_softc;
	struct tty	*msd_tty;		/* +0x18 */
	short		msd_half;		/* +0x1c: a mouse of double resolution */
	char		msd_buttons;		/* +0x1e */
	short		msd_state;		/* +0x20 */
	short		msd_jitter;		/* +0x22 */
	int		msd_baud;		/* +0x24 */
	int		msd_f28;
	int		msd_count;		/* +0x2c */
	int		msd_f30;
};

#define	NMOUSE		1

/*
 * The part of a serial line's structure used here (dev/sparc/zs_async.c).
 */
struct zsline {
	int	zs_pad[13];
	void	*zs_identity;			/* +0x34 */
	void	*zs_state;			/* +0x38 */
};

extern struct tty	zs_tty[];
extern dev_t		mousedev;
extern int		spl5(), spln();

int	ms_overrun_cnt;
int	ms_overrun_msg;
int	ms_jitter_thresh = 0;
int	ms_speedlimit = 8;
int	ms_speedlaw = 1;
int	ms_speed_count;
int	ms_maxspeed = 32;
int	msjitterrate = 12;
int	msjittertimeout;
int	MS_BUF_BYTES = 4096;
int	MS_DEBUG = 0;
struct msdata	msdata[NMOUSE];

static PCPointerEvent event, summedEvent;
static int seqBeingProcessed;
static int interruptPending = 0;

static struct msdata *msfind();
static void msflush(), msincr();

@implementation SUNMouse

int
MouseIntHandler(identity, state, ms)
	void *identity, *state;
	struct ms_softc *ms;
{
    struct mousebuf *b = ms->ms_buf;
    struct mouseinfo *mi;
    PCPointerEvent ev;

    mi = &b->mb_info[ms->ms_readoff++];
    if (ms->ms_readoff >= b->mb_size)
	ms->ms_readoff = 0;

    ev.data.values.leftButton = !(mi->mi_buttons & 4);
    ev.data.values.rightButton = !(mi->mi_buttons & 1);
    ev.data.buf[1] = mi->mi_x;
    ev.data.buf[2] = mi->mi_y;

    if (seqBeingProcessed) {
	summedEvent.data.buf[1] += ev.data.buf[1];
	summedEvent.data.buf[2] += ev.data.buf[2];
    } else {
	seqBeingProcessed = 1;
	event = ev;
	event.data.buf[1] += summedEvent.data.buf[1];
	event.data.buf[2] += summedEvent.data.buf[2];
	summedEvent.data.buf[1] = summedEvent.data.buf[2] = 0;
	IOGetTimestamp(&event.timeStamp);
	interruptPending = 1;
    }
}

- (void)interruptHandler
{
    if (target != nil)
    {
	[target dispatchPointerEvent:&event];
    }
    seqBeingProcessed = 0;	// Finished w/ event posted by MouseIntHandler
}

static void mouseThread(SUNMouse *_mouseObject)
// Description: This is the function which is executed as the I/O Thread.
//		It waits for messages from driverkit and dispatches them
//		as appropriate.
{
    kern_return_t	result;
    msg_header_t	msg, *msgPtr = &msg;
    port_t		mousePort = [_mouseObject interruptPort];

    while (TRUE) {
	msgPtr->msg_size = sizeof(msg);
	msgPtr->msg_local_port = _mouseObject->portSet;
	
	result = msg_receive(msgPtr, MSG_OPTION_NONE, 0);
	if (result != RCV_SUCCESS) {
	    IOLog("mouseThread: msg_receive() returned %d\n", result);
	    continue;
	}
	if (msgPtr->msg_id == IO_DEVICE_INTERRUPT_MSG)
	    [_mouseObject interruptHandler];
	else
	    IOLog("mouseThread: non intr msg received %d\n", result);
    }
}

- (BOOL)mouseInit:deviceDescription
// Description:	Initialize the mouse object.
{
    kern_return_t krtn;
    id		configTable;
    char	*val;

    [self setDeviceKind:"SUNMouse"];

    configTable = [[self deviceDescription] configTable];
    if (configTable == nil) {
    	IOLog("SUNMouse mouseInit: no configuration table\n");
        return NO;
    }

    val = (char *)[configTable valueForStringKey:"Resolution"];
    if (val == NULL) {
	IOLog("SUNMouse mouseInit: no resolution valuein config table\n");
	resolution = DEFAULTRES;
    } else {
	resolution = PCPatoi(val);
	if (resolution < 0)
	    resolution = DEFAULTRES;
    }

    [self enableAllInterrupts];
    seqBeingProcessed = 0;
    summedEvent.data.buf[1] = summedEvent.data.buf[2] = 0;

    krtn = port_set_allocate(task_self(), &portSet);
    if(krtn) {
	IOLog("mouseInit: port_set_allocate returned %d\n", krtn);
	return NO;
    }
    krtn = port_set_add(task_self(), portSet, [self interruptPort]);
    if(krtn) {
	IOLog("mouseInit: port_set_add returned %d\n", krtn);
	return(-1);
    }

    (void) IOForkThread((IOThreadFunc)mouseThread, self);
    return YES;	
}

- free
{
    [kbdDevice detachMouse];
    return [super free];
}

int
zsintr_ms(identity, state)
	void *identity, *state;
{
    if (interruptPending) {
	interruptPending = 0;
	IOSendInterrupt(identity, state, IO_DEVICE_INTERRUPT_MSG);
    }
}

- (BOOL) getHandler:(IOSPARCInterruptHandler *)handler
              level:(unsigned int *) ipl
	   argument:(unsigned int *) arg
       forInterrupt:(unsigned int) localInterrupt
{
    *handler = (IOSPARCInterruptHandler)zsintr_ms;
    *ipl = ZSVECTOR;
    *arg = 0xdeadbeef;
    return YES;
}

- (int)getResolution
{
    return resolution;
}

int
sunmouse_init()
{
	register struct tty *tp;

	if (mousedev == (dev_t)-1)
		printf("no mouse device present\n");
	else {
		tp = &zs_tty[ZSUNIT(mousedev)];
		tp->t_dev = mousedev;
		msopen(mousedev, tp);
	}
}

int
msopen(dev, tp)
	dev_t dev;
	struct tty *tp;
{
	register int i;
	register struct msdata *msd;
	register struct ms_softc *ms;
	register struct mousebuf *b;
	struct sgttyb sg;
	int err;

	for (i = 0; i < NMOUSE; i++)
		if (msdata[i].msd_tty == tp)
			return (0);
	for (i = 0; i < NMOUSE; i++)
		if (msdata[i].msd_tty == 0)
			goto found;
	return (EBUSY);

found:
	if (err = zsopen(dev, 1))
		return (err);
	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCGETP, &sg, 0))
		goto error;
	sg.sg_flags = RAW|EVENP|ODDP;
	sg.sg_ispeed = sg.sg_ospeed = B4800;
	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCSETP, &sg, 0))
		goto error;
	msd = &msdata[i];
	msd->msd_state = 0;
	msd->msd_tty = tp;
	ms = &msd->msd_softc;
	msd->msd_baud = B4800;
	msd->msd_f28 = 1;
	msd->msd_f30 = 0;
	if (msdata[i].msd_softc.ms_buf == 0) {
		ms->ms_bufbytes = MS_BUF_BYTES;
		b = (struct mousebuf *)kalloc(ms->ms_bufbytes);
		if (b == 0) {
			err = EINVAL;
			goto error;
		}
		blkclr(b, ms->ms_bufbytes);
		b->mb_size = 1 + (ms->ms_bufbytes - sizeof (struct mousebuf)) / sizeof (struct mouseinfo);
		ms->ms_buf = b;
		msjittertimeout = hz / msjitterrate;
		msflush(msd);
	}
	return (0);

error:
	blkclr(msd, sizeof (struct msdata));
	blkclr(ms, sizeof (struct ms_softc));
	return (err);
}

int
msclose(tp)
	struct tty *tp;
{
	register struct msdata *msd;
	register struct ms_softc *ms;

	msd = msfind(tp);
	if (msd == 0)
		return;
	ms = &msd->msd_softc;
	if (ms->ms_buf)
		kfree(ms->ms_buf, ms->ms_bufbytes);
	ttyclose(tp);
	blkclr(msd, sizeof (struct msdata));
	blkclr(ms, sizeof (struct ms_softc));
}

static void
msflush(msd)
	register struct msdata *msd;
{
	register struct ms_softc *ms = &msd->msd_softc;
	int s;

	s = spl5();
	ms->ms_readoff = 0;
	ms->ms_pad10[0] = 0;
	ms->ms_buf->mb_off = 0;
	ms->ms_f16 = 0;
	ms->ms_f18 = 0;
	ms->ms_f20 = 7;
	msd->msd_buttons = 7;
	ttyflush(msd->msd_tty, 1);
	spln(s);
}

#define	ABS(x)	((x) < 0 ? -(x) : (x))

int
msinput(c, tp)
	register char c;
	struct tty *tp;
{
	register struct msdata *msd;
	register struct ms_softc *ms;
	register struct mousebuf *b;
	register struct mouseinfo *mi;
	register int n;
	int thresh;

	msd = msfind(tp);
	if (msd == 0)
		return;
	ms = &msd->msd_softc;
	b = ms->ms_buf;
	if (b == 0)
		return;
	mi = &b->mb_info[b->mb_off];

	switch (msd->msd_state) {

	case 0:
		if ((c & 0xf0) != 0x80)
			return;
		mi->mi_buttons = c & 7;
		msd->msd_half = c & 8;
		msd->msd_count++;
		break;

	case 1:
		n = mi->mi_x + c;
		if (n <= 127) {
			if (n >= -128)
				mi->mi_x = n;
			else
				mi->mi_x = -128;
		} else
			mi->mi_x = 127;
		break;

	case 2:
		n = mi->mi_y - c;
		if (n <= 127) {
			if (n >= -128)
				mi->mi_y = n;
			else
				mi->mi_y = -128;
		} else
			mi->mi_y = 127;
		break;

	case 3:
		n = mi->mi_x + c;
		if (n <= 127) {
			if (n >= -128)
				mi->mi_x = n;
			else
				mi->mi_x = -128;
		} else
			mi->mi_x = 127;
		break;

	case 4:
		n = mi->mi_y - c;
		if (n <= 127) {
			if (n >= -128)
				mi->mi_y = n;
			else
				mi->mi_y = -128;
		} else
			mi->mi_y = 127;
		break;
	}

	if (msd->msd_state == 4 || (msd->msd_half && msd->msd_state == 2))
		msd->msd_state = 0;
	else {
		msd->msd_state++;
		return;
	}

	if (msd->msd_jitter) {
		untimeout(msincr, msd);
		msd->msd_jitter = 0;
	}
	if (mi->mi_buttons == msd->msd_buttons) {
		if (mi->mi_x == 0 && mi->mi_y == 0)
			return;
		thresh = ms_jitter_thresh;
		if (msd->msd_half)
			thresh <<= 1;
		if (ABS((int)mi->mi_x) <= thresh && ABS((int)mi->mi_y) <= thresh) {
			msd->msd_jitter = 1;
			timeout(msincr, msd, msjittertimeout);
			return;
		}
	}
	msd->msd_buttons = mi->mi_buttons;
	msincr(msd);
}

#define	CLIP(n, m)	((n) > (m) ? (m) : ((n) < -(m) ? -(m) : (n)))

static void
msincr(msd)
	register struct msdata *msd;
{
	register struct ms_softc *ms = &msd->msd_softc;
	register struct mousebuf *b;
	register struct mouseinfo *mi;
	struct zsline *zs = (struct zsline *)msd->msd_tty->t_addr;
	int xc, yc;
	char buttons;
	int limit = ms_speedlimit;
	int x, y, n;

	b = ms->ms_buf;
	if (b == 0)
		return;
	mi = &b->mb_info[b->mb_off];
	if (ms_speedlaw) {
		if (msd->msd_half)
			limit <<= 1;
		x = mi->mi_x;
		if (x < 0)
			x = -x;
		y = mi->mi_y;
		if (y < 0)
			y = -y;
		if (x > limit || y > limit)
			ms_speed_count++;
		if (x > limit) {
			n = (x - limit) >> 1;
			if (mi->mi_x > 0)
				n = mi->mi_x - n;
			else
				n = mi->mi_x + n;
			mi->mi_x = CLIP(n, ms_maxspeed);
		}
		if (y > limit) {
			n = (y - limit) >> 1;
			if (mi->mi_y > 0)
				n = mi->mi_y - n;
			else
				n = mi->mi_y + n;
			mi->mi_y = CLIP(n, ms_maxspeed);
		}
	}
	buttons = mi->mi_buttons;
	if (msd->msd_half) {
		xc = mi->mi_x & 1;
		yc = mi->mi_y & 1;
		mi->mi_x >>= 1;
		mi->mi_y >>= 1;
	} else
		xc = yc = 0;
	b->mb_off++;
	mi++;
	if (b->mb_off >= b->mb_size) {
		b->mb_off = 0;
		mi = b->mb_info;
	}
	if (b->mb_off == ms->ms_readoff) {
		if (ms_overrun_msg)
			printf("Mouse buffer flushed when overrun.\n");
		msflush(msd);
		ms_overrun_cnt++;
		mi = b->mb_info;
	}
	mi->mi_buttons = buttons;
	mi->mi_x = xc;
	mi->mi_y = yc;
	if (zs->zs_identity)
		MouseIntHandler(zs->zs_identity, zs->zs_state, ms);
}

static struct msdata *
msfind(tp)
	register struct tty *tp;
{
	register struct msdata *msd;
	register int i;

	for (i = 0, msd = msdata; i < NMOUSE; i++, msd++)
		if (msd->msd_tty == tp)
			return (msd);
	printf("mstptomsd called with unknown tp %X\n", tp);
	return (0);
}

static int
msnextbaud(baud)
	int baud;
{
	int next = B4800;

	switch (baud) {
	case B1200:
		next = B4800;
		break;
	case B4800:
		next = B1200;
		break;
	default:
		next = B4800;
	}
	return (next);
}

#define	BAUDNAME(b)	((b) == B4800 ? "B4800" : "B1200")

static void
mssetbaud(msd, tp)
	register struct msdata *msd;
	struct tty *tp;
{
	struct sgttyb sg;
	dev_t dev = tp->t_dev;
	int err;

	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCGETP, &sg, 0)) {
		log(LOG_NOTICE, "mouse baud rate change from %s to %s err=%x\n",
		    BAUDNAME(msd->msd_baud), BAUDNAME(sg.sg_ispeed), err);
		return;
	}
	sg.sg_flags = RAW|EVENP|ODDP;
	sg.sg_ispeed = sg.sg_ospeed = msnextbaud(msd->msd_baud);
	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCSETP, &sg, 0)) {
		log(LOG_NOTICE, "mouse baud rate change from %s to %s err=%x.\n",
		    BAUDNAME(msd->msd_baud), BAUDNAME(sg.sg_ispeed), err);
		return;
	}
	if (MS_DEBUG)
		log(LOG_NOTICE, "mouse baud rate change from %s to %s.\n",
		    BAUDNAME(msd->msd_baud), BAUDNAME(sg.sg_ispeed));
	msd->msd_baud = sg.sg_ispeed;
	msd->msd_f28 = 1;
	msd->msd_f30 = 0;
	msflush(msd);
}

int
mstrynextbaudrate(tp)
	struct tty *tp;
{
	register struct msdata *msd;

	msd = msfind(tp);
	if (msd && u.u_procp)
		mssetbaud(msd, tp);
}

@end
