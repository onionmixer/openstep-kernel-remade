/*
 * driverkit/i386/IOPCIDeviceDescriptionPrivate.h - kernel-private header (plan 345, D030).
 *
 * Needed by the libDriver PCI modules (plan 345), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/i386/IOPCIDeviceDescriptionPrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

@interface IOPCIDeviceDescription(Private)

- _initWithDelegate: delegate;

@end
