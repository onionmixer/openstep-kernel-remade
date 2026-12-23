/*
 * driverkit/disk_label.h - driverkit private header (plan 316, D030).
 *
 * Not in the OPENSTEP 4.2 SDK; needed by IODiskPartition.m, whose object matches
 * the original kernel bytes.  The text is nearly the same as Darwin 0.1
 * driverkit-1/driverkit/disk_label.h; kept as project-authored under D030, without Darwin's
 * notices (license judgement: D017).
 */

 
#import <bsd/dev/disk_label.h>

/*
 * Convert from native (m68k) disk structs to target. Used when reading
 * from disk.
 */
extern void get_partition(const char *source, partition_t *dest);
extern void get_disktab(const char *source, disktab_t *dest);
extern void get_dl_un(const char *source, dl_un_t *dest);
extern void get_disk_label(const char *source, disk_label_t *dest);


/*
 * Convert from target disk structs to native (m68k). Used when writing
 * to disk.
 */
extern void put_partition(const partition_t *source, char *dest);
extern void put_disktab(const disktab_t *source, char *dest);
extern void put_dl_un(const dl_un_t *source, char *dest);
extern void put_disk_label(const disk_label_t *source, char *dest);

