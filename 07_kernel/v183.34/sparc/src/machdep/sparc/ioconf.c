/*
 * ioconf.c -- the tables of the configured SPARC drivers.
 *
 * Reconstructed from the original OPENSTEP 4.2 SPARC kernel bytes (plan 1084,
 * D024): no reference text exists.  The file and structure names are
 * provisional.
 */

/* one entry of the driver table (as in autoconf.c) */
struct dev_opslist {
	struct dev_opslist	*devl_next;	/* 0, set by init_opslist() */
	struct dev_ops		*devl_ops;	/* 4 */
};

/* one configured SCSI target driver (24 bytes, as in scsi_config.c) */
struct sc_conf {
	struct sc_cdriver	*s_cdriver;	/* 0 */
	struct sc_driver	*s_driver;	/* 4 */
	char			*s_name;	/* 8 */
	char			*s_cname;	/* 12 */
	char			s_cunit;	/* 16 */
	char			s_target;	/* 17 */
	char			s_lun;		/* 18 */
	char			s_unit;		/* 19 */
	unsigned char		s_bus;		/* 20 */
};

extern struct dev_ops	obio_ops, iommu_ops, sbus_ops, zs_ops, ledma_ops,
			lebuf_ops, esp_ops, dma_ops, espdma_ops, sx_ops,
			s24_ops;

/*
 * There is no end mark: init_opslist() stops at the zero of scsi_conf[], which
 * follows at once in the original.
 */
struct dev_opslist av_opstab[] = {
	{ 0, &obio_ops },
	{ 0, &iommu_ops },
	{ 0, &sbus_ops },
	{ 0, &zs_ops },
	{ 0, &ledma_ops },
	{ 0, &lebuf_ops },
	{ 0, &esp_ops },
	{ 0, &dma_ops },
	{ 0, &espdma_ops },
	{ 0, &sx_ops },
	{ 0, &s24_ops },
};

/* no target driver is configured */
struct sc_conf scsi_conf[] = {
	{ 0 }
};
