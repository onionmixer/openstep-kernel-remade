/*
 * driverkit/configTablePrivate.h - kernel-private header (plan 346, D030).
 *
 * Needed by driverkit objects recorded earlier (plan 346 self-containment), whose objects
 * match the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/configTablePrivate.h; kept as project-authored under D030,
 * without Darwin's notices (license judgement: D017).
 */

#define IO_CONFIG_DATA_SIZE		4096

/*
 * Location of driver and system config table bundles.
 */ 
#define IO_CONFIG_DIR 	"/usr/Devices/"

/*
 * File names and extensions.
 */
#define IO_BUNDLE_EXTENSION		".config"
#define IO_TABLE_EXTENSION		".table"
#define IO_DEFAULT_TABLE_FILENAME	"Default.table"
#define IO_INSPECTOR_FILENAME		"Inspector.nib"
#define IO_SYSTEM_CONFIG_FILE 	"/usr/Devices/System.config/Instance0.table"
#define IO_SYSTEM_CONFIG_DIR 	"/usr/Devices/System.config/"
#define IO_BINARY_EXTENSION		"_reloc"

