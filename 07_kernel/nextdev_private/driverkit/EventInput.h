/*
 * driverkit/EventInput.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/EventInput.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#ifndef	_EVENT_INPUT_
#define _EVENT_INPUT_

#import <driverkit/EventDriver.h>

@interface EventDriver(Input) <IOEventSourceClient>

- runPeriodicEvent:(ns_time_t)nst;	// When to run periodic tasks next.
					// '0' implies NOW.
- scheduleNextPeriodicEvent;		// Schedule next periodic run
					// based on current event system state.
- (void)periodicEvents;			// Message invoked to run periodic
					// events.  This method may run in
					// IOTask or the kernel, on a softint
					// thread.
- (void)startCursor;			// Start the cursor running
- (int)pointToScreen:(Point*)p;		// Return screen number a point lies on

- attachDefaultEventSources;		// Connect to IOEventSource objects
- attachEventSource:(const char *)classname;	// Connect one IOEventSource object
- detachEventSources;			// Give up ownership of event sources

// Wait Cursor machinery
- (void)showWaitCursor;
- (void)hideWaitCursor;
- (void)animateWaitCursor;
- (void)changeCursor:(int)frame;

- doAutoDim;				// dim all displays
- undoAutoDim;				// Return display brightness to normal
- forceAutoDimState:(BOOL)dim;		// Force dim/undim.
- setBrightness:(int)b;			// Set the undimmed brightness
- (int)brightness;			// return undimmed brightness
- setAutoDimBrightness:(int)b;		// Set the dimmed brightness
- (int)autoDimBrightness;		// return dimmed brightness
- (int)currentBrightness;		// Return the current brightness
- setBrightness;			// Propagate state out to screens
- setAudioVolume:(int)v;		// Audio volume control
- setUserAudioVolume:(int)v;		// Audio volume control, from ext user
- (int)audioVolume;
- showCursor;
- hideCursor;
- moveCursor;

- setCursorPosition:(Point *)newLoc;	// Set abs cursor position
- _setCursorPosition:(Point *)newLoc atTime:(unsigned)t; // internal ONLY
- _setButtonState:(int)buttons atTime:(unsigned)t;	// internal ONLY

- registerEventSource:source;

@end

#endif	_EVENT_INPUT_

