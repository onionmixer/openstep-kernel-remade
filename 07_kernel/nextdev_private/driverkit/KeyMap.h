/*
 * driverkit/KeyMap.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/KeyMap.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <objc/Object.h>
#import <bsd/dev/ev_keymap.h>

/*
 * Key ip/down state is tracked in a bit list.  Bits are set
 * for key-down, and cleared for key-up.  The bit vector and macros
 * for it's manipulation are defined here.
 */
#define EVK_BITS_PER_UNIT	32
#define EVK_BITS_MASK		31
#define EVK_BITS_SHIFT		5	// 1<<5 == 32, for cheap divide
#define EVK_NUNITS ((NX_NUMKEYCODES + (EVK_BITS_PER_UNIT-1))/EVK_BITS_PER_UNIT)

typedef	unsigned long	kbdBitVector[EVK_NUNITS];

#define EVK_KEYDOWN(n, bits) \
	(bits)[((n)>>EVK_BITS_SHIFT)] |= (1 << ((n) & EVK_BITS_MASK))

#define EVK_KEYUP(n, bits) \
	(bits)[((n)>>EVK_BITS_SHIFT)] &= ~(1 << ((n) & EVK_BITS_MASK))

#define EVK_IS_KEYDOWN(n, bits) \
	(((bits)[((n)>>EVK_BITS_SHIFT)] & (1 << ((n) & EVK_BITS_MASK))) != 0)

/*
 * The following protocol must be implemented by any object which is a
 * KeyMap delegate.
 */
@protocol KeyMapDelegate

- keyboardEvent	:(int)eventType
	flags	:(unsigned)flags
	keyCode	:(unsigned)keyCode
	charCode:(unsigned)charCode
	charSet	:(unsigned)charSet
	originalCharCode:(unsigned)origCharCode
	originalCharSet:(unsigned)origCharSet;

- keyboardSpecialEvent:(unsigned)eventType
	flags	 :(unsigned)flags
	keyCode	:(unsigned)keyCode
	specialty:(unsigned)flavor;

- updateEventFlags:(unsigned)flags;	/* Does not generate events */

- (unsigned)eventFlags;			// Global event flags
- (unsigned)deviceFlags;		// per-device event flags
- setDeviceFlags:(unsigned)flags;	// Set device event flags
- (BOOL)alphaLock;			// current alpha-lock state
- setAlphaLock:(BOOL)val;		// Set current alpha-lock state
- (BOOL)charKeyActive;			// Is a character gen. key down?
- setCharKeyActive:(BOOL)val;		// Note that a char gen key is down.

@end /* KeyMapDelegate */

@interface KeyMap: Object
{
@private
	NXParsedKeyMapping	curMapping;	// current system-wide keymap
	id			keyMappingLock;	// Lock guarding keyMapping.
	id			delegate;	// KeyMap delegate
	BOOL			canFreeMapping;	// YES if map can be IOFreed.
}
- initFromKeyMapping	:(const unsigned char *)mapping
		length	:(int)len
		canFree	:(BOOL)canFree;
- setKeyMapping	:(const unsigned char *)mapping
		length	:(int)len
		canFree	:(BOOL)canFree;
- (const unsigned char *)keyMapping:(int *)len;
- (int)keyMappingLength;

- setDelegate:(id)delegate;
- delegate;

- free;

-doKeyboardEvent:(unsigned)key
	direction:(BOOL)down
	keyBits	:(kbdBitVector)keyBits;

/* Private API */
- _parseKeyMapping:(const unsigned char *)mapping
	length:(int)mappingLen
	into:(NXParsedKeyMapping *)newMapping;

- (void)_calcModBit	:(int)bit
		keyBits	:(kbdBitVector)keyBits;
- (void)_doModCalc:(int)key keyBits:(kbdBitVector)keyBits;
- (void)_doCharGen:(int)keyCode
		direction:(BOOL)down;

@end

