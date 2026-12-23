/*
 * driverkit/IODirectDevicePrivate.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver bus and display modules (plan 345) and earlier driverkit objects, whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/IODirectDevicePrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

@interface IODirectDevice(Private)

- _deviceDescriptionDelegate;

@end

typedef enum { NONE, EISA, HPPA, SPARC, ArchPPC }	Arch;

struct _private {
    Arch	type;
};
