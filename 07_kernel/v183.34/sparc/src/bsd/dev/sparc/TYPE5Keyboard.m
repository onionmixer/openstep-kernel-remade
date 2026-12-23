/*
 * TYPE5Keyboard.m (plan 1068): the SPARC form.
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel bytes (D024,
 * original module "bsd/dev/sparc/TYPE5Keyboard.m", 0xf00c0bdc-0xf00c1fe8).
 * The C functions and their names of fields and statics are written from the
 * bytes; the ObjC part is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/PS2Keyboard.m; kept as project-authored under
 * D027/D030.  The notices of PS2Keyboard.m follow this comment (plan 1127,
 * D426; license judgement: D017).
 */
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
 */
/* Modified 2026-12-23: see 07_kernel/MODIFICATIONS.md */

// Notes:
// * To find things that need to be fixed, search for FIX, to find questions
//   to be resolved, search for ASK, to find stuff that still needs to be
//   done, search for TO DO.

#import <sys/param.h>
#import <sys/systm.h>
#import <sys/kernel.h>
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
#import <bsd/dev/sparc/TYPE5Keyboard.h>
#import <bsd/dev/i386/PCKeyboardDefs.h>
#import <driverkit/sparc/directDevice.h>
#import <driverkit/sparc/driverTypes.h>
#import <bsd/dev/ev_types.h>

// The key codes of the Type 5 keyboard used here
#define	KEYCODE_NUMLOCK		0x62
#define	KEYCODE_LALT		0x78
#define	KEYCODE_RALT		0x7a

#define	MAX_PENDING_EVENTS	5
#define	ZSVECTOR		0x16	/* the interrupt vector of the serial chip */

/*
 * The tables of one keyboard layout (names provisional).
 */
struct keyboard {
	struct keymap	*k_normal;
	struct keymap	*k_shifted;
	struct keymap	*k_caps;
	struct keymap	*k_altgraph;
	struct keymap	*k_numlock;
	struct keymap	*k_control;
	struct keymap	*k_up;
	int		k_pad[2];
	unsigned char	k_abort1;		/* +0x24 */
	unsigned char	k_abort2;		/* +0x25 */
};

/*
 * The state of a keyboard and the data of its line (names provisional).
 */
struct kbdstate {
	unsigned char	k_id;
	unsigned char	k_idstate;		/* finding out what is there */
	unsigned char	k_state;		/* of the abort sequence */
	unsigned char	k_rptkey;		/* the key that repeats */
	int		k_bucky;
	int		k_shift;
	struct keyboard	*k_table;
	int		k_resv;
};						/* 20 bytes */

struct kbddata {
	struct kbdstate	kd_state;
	int		kd_translate;		/* +0x14 */
	int		kd_open;		/* +0x18 */
	struct tty	*kd_tty;		/* +0x1c */
	char		kd_pad[10];
	char		kd_leds;		/* +0x2a */
	unsigned char	kd_layout;		/* +0x2b */
};

#define	NKBD		4

/* k_id */
#define	KB_VT100	1
#define	KB_SUN4		4
#define	KB_NONE		0xf

/* k_idstate */
#define	KID_NONE	0
#define	KID_IDLE	1
#define	KID_LKB1	2
#define	KID_OK		3

/* k_state */
#define	KST_NORMAL	0
#define	KST_ABORT1	1
#define	KST_ID		2
#define	KST_ID1		3
#define	KST_LAYOUT	4

/* what the keyboard sends */
#define	KEY_RESETKEY	0xff
#define	KEY_LAYOUTKEY	0xfe
#define	KEY_IDLEKEY	0x7f

/* what it is sent */
#define	KCMD_RESET	0x01
#define	KCMD_CLICK	0x0a
#define	KCMD_NOCLICK	0x0b
#define	KCMD_LEDS	0x0e
#define	KCMD_LAYOUT	0x0f

extern struct tty	zs_tty[];
extern struct keyboard	*keytables;
extern int		keyclick;
extern int		spl5(), spln(), zsstealkey(), zsintr();

id	type5kbd_owner;

int	kbd_overflow_cnt;
int	kbd_overflow_msg = 1;
int	kbd_repeatdelay;
int	kbd_repeatrate;

dev_t	kbddev = -1;
int	kbddevopen = 0;

struct kbddata	kbddata[NKBD];

static TYPE5Keyboard *_kbdObj;
static PCKeyboardEvent _pendingEvents[MAX_PENDING_EVENTS];
static int _eventIndex;
static BOOL _manualDataHandling;

//
// BEGIN:	Definitions used to keep track of key state
//
// NOTES:	Key up/down state is tracked in a bit list.  Bits are set
//		for key-down, and cleared for key-up.  The bit vector and
//		macros for it's manipulation are defined here.
#define KBV_BITS_PER_UNIT	32
#define KBV_BITS_MASK		31
#define KBV_BITS_SHIFT		5	// 1<<5 == 32, for cheap divide
#define KBV_NUNITS ((128 + (KBV_BITS_PER_UNIT-1))/KBV_BITS_PER_UNIT)

#define KBV_KEYDOWN(n, bits) \
	(bits)[((n)>>KBV_BITS_SHIFT)] |= (1 << ((n) & KBV_BITS_MASK))

#define KBV_KEYUP(n, bits) \
	(bits)[((n)>>KBV_BITS_SHIFT)] &= ~(1 << ((n) & KBV_BITS_MASK))

#define KBV_IS_KEYDOWN(n, bits) \
	(((bits)[((n)>>KBV_BITS_SHIFT)] & (1 << ((n) & KBV_BITS_MASK))) != 0)

static unsigned long	_kbdBitVector[KBV_NUNITS];
//
// END:		Definitions used to keep track of key state
//

static struct kbddata *kbdfind();
static int kbdscan();
static void kbdsetid();

@implementation TYPE5Keyboard

static void EnqueueAltUp(int keyCode, ns_time_t stamp)
// Description:	Enqueue an event that corresponds to an ALT key coming up
{
    PCKeyboardEvent event;
    
    if (_eventIndex != MAX_PENDING_EVENTS)
    {
	event.keyCode = keyCode;
	event.goingDown = 0;
	event.timeStamp = stamp;
	_pendingEvents[_eventIndex++] = event;
    }
}

static BOOL SpecialKeys(PCKeyboardEvent *event, void *state)
// Description:	Test whether we have encountered a special key sequence.
//		If we have a special sequence, then we invoke mini_mon
//		appropriately and return YES. Otherwise we return NO.
{
    if (event->keyCode == KEYCODE_NUMLOCK && event->goingDown)
    {
	if (KBV_IS_KEYDOWN(KEYCODE_RALT, _kbdBitVector))
	{
	    if (KBV_IS_KEYDOWN(KEYCODE_LALT, _kbdBitVector))
	    {
		mini_mon("", "Kernel Debugger", state);
		EnqueueAltUp(KEYCODE_LALT, event->timeStamp);
	    }
	    else
		mini_mon("restart", "Restart", state);
	    EnqueueAltUp(KEYCODE_RALT , event->timeStamp);
	    return YES;
	}
    }
    
    return NO;
}

int
kbdopen(dev, tp)
	dev_t dev;
	struct tty *tp;
{
	register struct kbddata *k;
	register int i;
	struct sgttyb sg;
	int err;

	for (i = 0; i < NKBD; i++)
		if (kbddata[i].kd_tty == tp)
			return (0);
	for (i = 0; i < NKBD; i++) {
		k = &kbddata[i];
		if (k->kd_tty == 0)
			goto found;
	}
	return (EBUSY);

found:
	stop_mon_clock();
	hz = 100;
	zsopen(dev, 1);
	kbddevopen = 1;
	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCGETP, &sg, 0))
		goto out;
	sg.sg_flags = RAW;
	sg.sg_ispeed = sg.sg_ospeed = B1200;
	if (err = (*cdevsw[major(dev)].d_ioctl)(dev, TIOCSETP, &sg, 0))
		goto out;
	k->kd_tty = tp;
	k->kd_open = 1;
	k->kd_translate = 3;
	kbd_setwrite();
	kbdreset(tp);
	sunmouse_init();
out:
	return (err);
}

int
kbdflush(tp)
	struct tty *tp;
{
	(void) kbdfind(&tp);
	kbdcancelrpt(tp);
}

int
kbduse(tp, key, k1)
	struct tty *tp;
	unsigned char key;
	struct kbddata *k1;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	if (k == 0)
		return;
	if (!k->kd_open || !k->kd_translate)
		cninput((char)key, tp);
	else
		IOLog("kbduse: need to xlate keycode=%x tp=%x.\n", key, tp);
}

int
cninput(c, tp)
	char c;
	struct tty *tp;
{
	if (tp->t_state & TS_ISOPEN)
		(*linesw[tp->t_line].l_rint)(c, tp);
}

/*
 * The entry of a line; the first one for a line that has none.
 */
static struct kbddata *
kbdfind(tpp)
	struct tty **tpp;
{
	register struct kbddata *k;
	register int i = 0;
	register struct tty *tp = *tpp;

	for (k = &kbddata[0]; i < NKBD; i++, k++)
		if (k->kd_tty == tp)
			return (k);
	return (&kbddata[0]);
}

int	kbdwriteenable = 0;
int	kbdclick = -1;

int
kbd_setwrite()
{
	kbdwriteenable = 1;
}

int
kbdcmd(tp, cmd)
	struct tty *tp;
	char cmd;
{
	int s;

	if (kbdwriteenable) {
		s = spl5();
		putc(cmd, &tp->t_outq);
		(*tp->t_oproc)(tp);
		spln(s);
	}
	if (cmd == KCMD_NOCLICK)
		kbdclick = 0;
	else if (cmd == KCMD_CLICK)
		kbdclick = 1;
}

int
kbdreset(tp)
	struct tty *tp;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	if (k) {
		if (k->kd_open) {
			k->kd_state.k_idstate = KID_NONE;
			k->kd_state.k_state = KST_NORMAL;
			kbdcmd(tp, KCMD_RESET);
		} else {
			blkclr(&k->kd_state, sizeof (struct kbdstate));
			k->kd_state.k_id = KB_NONE;
			k->kd_state.k_idstate = KID_OK;
		}
	}
}

int
kbdidletimeout(tp)
	struct tty *tp;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	untimeout(kbdidletimeout, tp);
	if (k && k->kd_state.k_idstate == KID_IDLE)
		kbdscan(KEY_IDLEKEY, tp);
}

/*
 * One character of the keyboard; the value is 1 for a key and 0 for one of
 * the keyboard's own messages.
 */
static int
kbdscan(key, tp)
	register unsigned char key;
	struct tty *tp;
{
	register struct kbddata *kd;
	register struct kbdstate *k;
	register int ret;

	kd = kbdfind(&tp);
	ret = 0;
	if (kd == 0)
		return (0);
	k = &kd->kd_state;

	switch (k->k_idstate) {

	case KID_NONE:
		if (key == KEY_IDLEKEY) {
			k->k_idstate = KID_IDLE;
			timeout(kbdidletimeout, tp, hz / 10);
		} else if (key == KEY_RESETKEY)
			k->k_idstate = KID_LKB1;
		return (0);

	case KID_IDLE:
		if (key == KEY_IDLEKEY)
			kbdsetid(tp, 0);
		else if (key == KEY_RESETKEY)
			k->k_idstate = KID_LKB1;
		else if (key & 0x80)
			kbdsetid(tp, (key & 0x40) | KB_VT100);
		else
			kbdreset(tp);
		return (0);

	case KID_LKB1:
		switch (key) {
		case KB_SUN4:
			kbdcmd(tp, KCMD_LAYOUT);
			/* fall through */
		case 0x81:
			kbdsetid(tp, key);
			switch (kbdclick) {
			case -1:
			default:
				if (keyclick)
					kbdcmd(tp, KCMD_CLICK);
				else
					kbdcmd(tp, KCMD_NOCLICK);
				break;
			case 1:
				kbdcmd(tp, KCMD_CLICK);
				break;
			case 0:
				kbdcmd(tp, KCMD_NOCLICK);
				break;
			}
			break;
		default:
			kbdreset(tp);
			break;
		}
		return (0);

	case KID_OK:
		if ((key == 0 && k->k_state != KST_LAYOUT) || key == KEY_RESETKEY) {
			kbdreset(tp);
			return (0);
		}
		break;
	}

	switch (k->k_state) {

	normal:
		k->k_state = KST_NORMAL;
		/* fall through */
	case KST_NORMAL:
		if (k->k_table && key == k->k_table->k_abort1) {
			k->k_state = KST_ABORT1;
			break;
		}
		if (key == KEY_LAYOUTKEY) {
			k->k_state = KST_LAYOUT;
			break;
		}
		ret = 1;
		if (key == KEY_IDLEKEY) {
			k->k_state = KST_ID;
			ret = 0;
		}
		break;

	case KST_ID:
		if (key & 0x80) {
			if (k->k_id == KB_VT100)
				k->k_state = KST_ID1;
			else if (key == KEY_LAYOUTKEY)
				k->k_state = KST_LAYOUT;
			else
				kbdreset(tp);
			break;
		}
		if (key != KEY_IDLEKEY)
			goto normal;
		break;

	case KST_ID1:
		if (key == KEY_IDLEKEY) {
			k->k_state = KST_ID;
			break;
		}
		goto normal;

	case KST_LAYOUT:
		kd->kd_layout = key;
		k->k_state = KST_NORMAL;
		break;

	case KST_ABORT1:
		if (k->k_table) {
			if (key == k->k_table->k_abort2) {
				us_spin(100000);
				prom_enter_mon();
				k->k_state = KST_NORMAL;
				ret = 0;
				break;
			}
			ret = 0;
			goto normal;
		}
		break;

	case 5:
	case 6:
	case 7:
		if (key != KEY_IDLEKEY)
			ret = 0;
		break;
	}
	return (ret);
}

static void
kbdsetid(tp, id1)
	struct tty *tp;
	int id1;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	if (k == 0)
		return;
	k->kd_state.k_id = id1 & 0xf;
	k->kd_state.k_idstate = KID_OK;
	k->kd_state.k_shift = 0;
	if (id1 & 0x40)
		k->kd_state.k_shift = 1;
	k->kd_state.k_bucky = 0;
	k->kd_state.k_table = keytables;
	k->kd_state.k_rptkey = KEY_IDLEKEY;
}

struct keymap *
settable(tp, mask)
	struct tty *tp;
	register unsigned int mask;
{
	register struct kbddata *k;
	register struct keyboard *kt;

	k = kbdfind(&tp);
	kt = keytables;
	if (k == 0 || kt == 0)
		return (0);
	if (mask & 0x80)
		return (kt->k_up);
	if (mask & 0x800)
		return (kt->k_numlock);
	if (mask & 0x30)
		return (kt->k_control);
	if (mask & 0x200)
		return (kt->k_altgraph);
	if (mask & 0xe)
		return (kt->k_shifted);
	if (mask & 1)
		return (kt->k_caps);
	return (kt->k_normal);
}

int
kbdrpt(tp)
	struct tty *tp;
{
	register struct kbddata *k;
	int s;

	k = kbdfind(&tp);
	if (k) {
		s = spl5();
		kbdkeyreleased(tp, k->kd_state.k_rptkey & 0x7f);
		kbduse(tp, k->kd_state.k_rptkey, k);
		spln(s);
	}
}

int
kbdcancelrpt(tp)
	struct tty *tp;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	if (k && k->kd_state.k_rptkey != KEY_IDLEKEY)
		k->kd_state.k_rptkey = KEY_IDLEKEY;
}

/*
 * A number in decimal, written backwards from the end of the buffer; the low
 * bit is taken apart so that the division is of a positive number.
 */
char *
strsetwithdecimal(buf, val, size)
	char *buf;
	unsigned int val, size;
{
	int half = 5;
	char *p;
	int low;
	char *digits = "0123456789abcdef";

	p = buf + size;
	*--p = 0;
	while (val) {
		low = val & 1;
		val >>= 1;
		*--p = digits[(val % half) * 2 + low];
		val /= half;
	}
	return (p);
}

int
kbdfreset(tp)
	struct tty *tp;
{
	kbdflush(tp);
	kbdreset(tp);
}

static void
kbdsetleds(tp)
	struct tty *tp;
{
	register struct kbddata *k;

	k = kbdfind(&tp);
	if (k && k->kd_state.k_id == KB_SUN4) {
		kbdcmd(tp, KCMD_LEDS);
		kbdcmd(tp, k->kd_leds);
	}
}

int
kbdkeyreleased(tp, key)
	struct tty *tp;
	int key;
{
}

static inline
PCKeyboardEvent *ScancodeToKeyEvent(unsigned char key, struct tty *tp)
// Description: Take a code from the keyboard and package it up into
//		a PCKeyboard event. If it is no key, or a key that is down
//		already, return a NIL pointer.
{
    static PCKeyboardEvent event;

    if (kbdscan(key, tp) == 0)
	return ((PCKeyboardEvent *) 0);

    event.keyCode = key & ~0x80;
    IOGetTimestamp(&event.timeStamp);
    event.goingDown = !(key & 0x80);

    if (event.goingDown)
    {
        if (KBV_IS_KEYDOWN(event.keyCode, _kbdBitVector))
            return (PCKeyboardEvent *)0;
	else
	    KBV_KEYDOWN(event.keyCode, _kbdBitVector);
    }
    else
        KBV_KEYUP(event.keyCode, _kbdBitVector);
    
    return (&event);
}

/*
 * The part of a serial line's structure used here (dev/sparc/zs_async.c);
 * the driver's interrupt identity and state are kept in it.
 */
struct zsline {
	int	zs_pad[13];
	void	*zs_identity;			/* +0x34 */
	void	*zs_state;			/* +0x38 */
};

void
kbdIntHandler(c, tp)
	int c;
	struct tty *tp;
// Description:	Called by the serial driver with a character of the keyboard.
//		It turns it into an event and adds it to a queue
//		of events for the high level interrupt handler to process.
//		It then causes an interrupt message to be sent.
{
    PCKeyboardEvent *event;
    void *identity = ((struct zsline *)tp->t_addr)->zs_identity;
    void *state = ((struct zsline *)tp->t_addr)->zs_state;

    if (identity == 0)
	return;

    if (_manualDataHandling == YES)
        return;

    if ( (event = ScancodeToKeyEvent(c, tp)) )
    {
        if (SpecialKeys(event, state) == NO)
	{
	    // Add this event to the queue. If there is no room in the queue,
	    // we toss the event.
	    if (_eventIndex == MAX_PENDING_EVENTS)
		return;
	    _pendingEvents[_eventIndex++] = *event;
	}
	
        // This call causes an interrupt message to be sent. Note that
	// if a previous message is outstanding, this call does nothing.
	// That is, no new message is queued.
	IOSendInterrupt(identity, state, IO_DEVICE_INTERRUPT_MSG);
    }
}

- (void)interruptHandler
// Description:	This method is invoked by the I/O Thread when a keyboard
//		interrupt message has been recieved. This method reads
//		the keycode, processes it into a PCKeyboardEvent and
//		sends it to our owner.
{
    int oldIPL, nEvents, i;
    PCKeyboardEvent events[MAX_PENDING_EVENTS];

    if (_owner == nil)
        return;		// After all that, no one is interested!

    // Safely copy the events from the pending queue
    oldIPL = spl5();
    if (_eventIndex == 1)
        events[0] = _pendingEvents[0];
    else
	bcopy(_pendingEvents, events, sizeof(PCKeyboardEvent) * _eventIndex);
    nEvents = _eventIndex;
    _eventIndex = 0;
    (void)spln(oldIPL);
    
    for (i = 0; i < nEvents; i++)
    {
	[_owner dispatchKeyboardEvent:&events[i]];
    }
}


static void kbdThread(TYPE5Keyboard *_kbdObject)
// Description: This is the function which is executed as the I/O Thread.
//		It waits for messages from driverkit and dispatches them
//		as appropriate.
{
    kern_return_t	result;
    msg_header_t	msg, *msgPtr = &msg;
    port_t		kbdPort = [_kbdObject interruptPort];
    
    //
    // Main loop. Wait for incoming messages, dispatch as appropriate.
    //
    while (TRUE) {
	msgPtr->msg_size = sizeof(msg);
	msgPtr->msg_local_port = _kbdObject->portSet;
	
	result = msg_receive(msgPtr, MSG_OPTION_NONE, 0);
	if (result != RCV_SUCCESS) {
	    IOLog("kbdThread: msg_receive() returned %d\n", result);
	    continue;
	}
        if (msgPtr->msg_id == IO_DEVICE_INTERRUPT_MSG)
	{
	    if (msgPtr->msg_local_port ==  kbdPort)
	        [_kbdObject interruptHandler];   
	    else if (msgPtr->msg_local_port ==  _kbdObject->mouseIntPort)
	        [_kbdObject->mouseObject interruptHandler];   
	    else
		IOLog("kbdThread: Bogus msg_local_port\n");
	}
	else
	    IOLog("kbdThread: non intr msg received %d\n", result);
    }
}

- (BOOL)kbdInit:deviceDescription
// Description:	Initialize the keyboard object. Returns NO on error.
{
    kern_return_t krtn;
    id configTable;
    char *keyStr;

    lastSent = 0;
    extendCount = 0;
    mouseObject = 0;
    _owner = nil;
    type5kbd_owner = nil;
    _desiredOwner = nil;
    _ownerLock = [NXLock new];

    // Obtain keyboard interface and hander IDs from config table.
    configTable = [[self deviceDescription] configTable];
    if (configTable == nil) {
	IOLog("TYPE5Keyboard kbdInit: no configuration table\n");
	return NO;
    }
    keyStr = (char *)[configTable valueForStringKey:"Interface"];
    if (keyStr == NULL) {
	IOLog("TYPE5Keyboard kbdInit: no Interface ID; use default\n");
	interfaceId = NX_EVS_DEVICE_INTERFACE_TYPE5;
    } else
	interfaceId = PCPatoi(keyStr);
    keyStr = (char *)[configTable valueForStringKey:"Handler ID"];
    if (keyStr == NULL) {
	IOLog("TYPE5Keyboard kbdInit: no Handler ID; use default\n");
	handlerId = 0;
    } else
	handlerId = PCPatoi(keyStr);

    // We create this portSet to contain the interrupt port for
    // the keyboard and the interrupt port for the mouse. When the
    // mouse object is created, it will call us and provide it's
    // interruptPort to add to the portSet.
    [self enableAllInterrupts];
    krtn = port_set_allocate(task_self(), &portSet);
    if(krtn) {
	IOLog("kbdInit: port_set_allocate returned %d\n", krtn);
	return NO;
    }
    krtn = port_set_add(task_self(), portSet, [self interruptPort]);
    if(krtn) {
	IOLog("kbdInit: port_set_add returned %d\n", krtn);
	return(-1);
    }

    (void) IOForkThread((IOThreadFunc)kbdThread, self);
    return YES;	
}
+ (BOOL)probe:deviceDescription
// Description:	Bring a new instance into existance.
{
    TYPE5Keyboard *inst;
    
    //
    // Create an instance and initialize some basic instance variables.
    //
    inst = [[self alloc] initFromDeviceDescription:deviceDescription];

    [inst setUnit: 0];
    [inst setName:"TYPE5Keyboard0"];
    [inst setDeviceKind:"TYPE5Keyboard"];

    //
    // Proceed with initialization.
    //
    if ([inst kbdInit:deviceDescription] == NO) {
	IOLog("TYPE5Keyboard probe: kdbInit failed\n");
	[inst free];
	return NO;
    }
    else
	[inst registerDevice];

    
    _kbdObj = inst;
    return YES;
}

- (BOOL) getHandler:(IOSPARCInterruptHandler *)handler
              level:(unsigned int *) ipl
	   argument:(unsigned int *) arg
       forInterrupt:(unsigned int) localInterrupt
{
    remintr(ZSVECTOR, zsintr);
    *handler = (IOSPARCInterruptHandler)zsintr;
    *ipl = ZSVECTOR;
    *arg = (unsigned int)self;
    return YES;
}

- free
// Description:	Frees an instance.
{
    [_ownerLock free];
    return [super free];
}

- (int)attachMouse:mouseObj withPort:(port_t)mousePort
// Description:	Add the given port to the port set that we use to listen
//		for interrupt messages. When we get a message on the mousePort,
//		we dispatch it to mouseObj. This routine also initializes the
//		mouse related parts of the controller.
{
    kern_return_t krtn;

    mouseObject = mouseObj;
    mouseIntPort = mousePort;
    krtn = port_set_add(task_self(), portSet, mouseIntPort);
    if (krtn) {
	IOLog("attachMouse: port_set_add returned %d\n", krtn);
	return(-1);
    }

    return(0);
}

- (void)detachMouse
// Description:	Don't listen on the mouse port any longer.
{
	if (mouseObject == 0)
		return;
	return;
}

- (int)interfaceId
// Description:       return keyboard interface ID.
{
    return interfaceId;
}

- (int)handlerId
// Description:       return keyboard handler ID.
{
    return handlerId;
}

- (void)setAlphaLockFeedback:(BOOL)locked
// Description:	Set the keyboard LEDs to indicate the state of alpha lock
{
    struct tty *tp = &zs_tty[minor(kbddev)];
    struct kbddata *k;

    k = kbdfind(&tp);
    if (locked)
	k->kd_leds |= 8;
    else
	k->kd_leds &= ~8;
    kbdsetleds(tp);
}

PCKeyboardEvent *TYPE5StealKeyEvent()
// Description:	Call this routine to steal a keyboard event directly
//		from the hardware. Must be called from interrupt level.
{
    unsigned char key;

    key = zsstealkey();
    return ScancodeToKeyEvent(key, &zs_tty[minor(kbddev)]);
}

//
// BEGIN:	Implementation of the PCKeyboardExported protocol
//
- (IOReturn)becomeOwner		: client;
// Description:	Register for event dispatch via device-specific protocol.
//		(See the dispatchKeyboardEvent method)
//		Returns IO_R_SUCCESS if successful, else IO_R_BUSY. The
//		relinquishOwnershipRequest: method may be called on another
//		client during the execution of this method.
{
    IOReturn rtn;
    
    [_ownerLock lock];
    if(_owner != nil) {
	if([_owner respondsTo:@selector(relinquishOwnershipRequest:)])
	{
	    rtn = [_owner relinquishOwnershipRequest:self];
	}
	else {
	    IOLog("%s: owner %s does not respond to "
		    "relinquishOwnershipRequest:\n",
		    [self name], [_owner name]);
	    rtn = IO_R_BUSY;
	}

	if(rtn == IO_R_SUCCESS) {
	    _owner = client;
	    type5kbd_owner = client;
	}
	else {
	    // NEGOTIATION FAILED
	}
    }
    else {
	_owner = client;
	type5kbd_owner = client;
	rtn = IO_R_SUCCESS;
    }
    [_ownerLock unlock];
    return rtn;
}

- (IOReturn)relinquishOwnership	: client;
// Description:	Relinquish ownership. Returns IO_R_BUSY if caller is not
//		current owner.
{
    IOReturn rtn;
    
    [_ownerLock lock];
    if(_owner == client) {
	rtn = IO_R_SUCCESS;
	_owner = nil;
	type5kbd_owner = nil;
    }
    else {
	rtn = IO_R_BUSY;
    }
    [_ownerLock unlock];
    if((rtn == IO_R_SUCCESS) && 
	_desiredOwner &&
	(_desiredOwner != client)) {
	    /*
	     * Notify this potential client that it can take over.
	     * We'll most likely be called back during this method,
	     * which is why we released _ownerLock.
	     */
	    if([_desiredOwner respondsTo:@selector(canBecomeOwner:)]) {
		[_desiredOwner canBecomeOwner:self];
	    }
	    else {
		IOLog("%s: desiredOwner does not respond to "
			"canBecomeOwner:\n", [self name]);
	    }
    }
    return rtn;
}


- (IOReturn)desireOwnership	: client;
// Description:	Request notification (via canBecomeOwner:) when
//		relinquishOwnership: is called. This allows one potential
//		client to place itself "next in line" for ownership. The
//		queue is only one deep.
{
    IOReturn rtn;
    
    [_ownerLock lock];
    if(_desiredOwner && (_desiredOwner != client)) {
	rtn = IO_R_BUSY;
    }
    else {
	_desiredOwner = client;
	rtn = IO_R_SUCCESS;
    }
    [_ownerLock unlock];
    return rtn;	
}
@end
