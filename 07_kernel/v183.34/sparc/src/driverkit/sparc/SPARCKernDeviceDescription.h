/*
 * SPARCKernDeviceDescription.h (plan 1066).
 *
 * Written for this project from the OPENSTEP 4.2 SPARC kernel's ObjC records
 * (D024).  The struct and tag names dev_info, dev_reg, dev_intr, dev_ops and
 * dev_rng are those of the records; the field names are provisional.
 */

#ifdef	DRIVER_PRIVATE

#import <driverkit/KernDeviceDescription.h>

struct dev_info {
	struct dev_info	*devi_parent;
	struct dev_info	*devi_next;
	struct dev_info	*devi_slaves;
	char		*devi_name;
	int		devi_nreg;
	struct dev_reg	*devi_reg;
	int		devi_nintr;
	struct dev_intr	*devi_intr;
	struct dev_ops	*devi_driver;
	char		*devi_data;
	int		devi_nodeid;
	int		devi_unit;
	int		devi_nrng;
	struct dev_rng	*devi_rng;
};

struct dev_intr {
	int		int_pri;
	int		int_vec;
};

@interface SPARCKernDeviceDescription : KernDeviceDescription
{
@private
    id		_devinfo;
}

- allocateResourcesForKey:(const char *)aKey;
- parseIntrResourceByKey:(const char *)aKey;
- addDeviceInfo:(struct dev_info *)devinfo;
- (struct dev_info *)getDeviceInfo;

@end

#endif	/* DRIVER_PRIVATE */
