/*
 * driverkit/configTableKern.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/configTableKern.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#import <driverkit/IOConfigTable.h>

@interface IOConfigTable(KernelPrivate)

/*
 * Create a new instance for specified IOConfigData text. 
 */
+ newForConfigData : (const char *)configData;

@end
