/*
 * bsd/dev/i386/kbd_entries.h - kernel-private header (plan 327, D032).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by bsd/dev/i386/kmDevice.m, whose object
 * matches the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * kernel/bsd/dev/i386/kbd_entries.h; kept as project-authored under D030/D032,
 * without Darwin's notices (license judgement: D017).
 */

#ifdef	KERNEL_PRIVATE

#import	<bsd/dev/evsio.h>
#import <driverkit/IOEventSource.h>
#import	<bsd/dev/i386/PCKeyboardDefs.h>

struct keyboard_entries {
    int (*keyboard_reboot)();
    int (*steal_keyboard_event)();
};

void keyboard_reboot(void);
PCKeyboardEvent *steal_keyboard_event(void);
void register_keyboard_entries(struct keyboard_entries *list);

#endif	/* KERNEL_PRIVATE */
