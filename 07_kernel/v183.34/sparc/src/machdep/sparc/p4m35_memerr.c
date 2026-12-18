/*
 * machdep/sparc/p4m35_memerr.c -- the memory errors of the p4m35.
 *
 * Authored for this project (D024, D237; plans 1025 and 1026; D363,
 * D364): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a6bec, 0xf00a6e5c),
 * __data [0xf011aea8, 0xf011b100).
 * p4m35_parerr_recover() returns no value, as in the original, although
 * p4m35_ebe_handler() compares the value with -1.
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf00a5308, 0xf00a6e5c) into
 * clock.c, async_fault.c and p4m35_memerr.c is the user choice (D364);
 * async_fault.c joined with p4m35_memerr.c gives the same bytes.
 */

extern int	use_pe;

extern int	printf();
extern void	panic();
extern int	mmu_getctx(), mmu_probe();
extern void	p4m35_memerr_init_asm(), p4m35_memerr_disable_asm();
extern void	memerr_disable(), memerr_init(), stphys();
extern unsigned int	ldphys();

extern int	p4m35_parerr_reset(), p4m35_parerr_recover();

/*
 * The memory errors of the p4m35.
 */
void
p4m35_memerr_init()
{
	if (use_pe)
		p4m35_memerr_init_asm();
	else
		printf("parity checking disabled\n");
}

void
p4m35_memerr_disable()
{
	p4m35_memerr_disable_asm();
}

/*
 * A synchronous (0) or an asynchronous (1) memory error.
 */
void
p4m35_ebe_handler(type, reg, addr)
	int		type;
	unsigned int	reg;
	unsigned int	addr;
{
	int		pte;
	register int	*ptep = &pte;
	int		ctx, transient;

	switch (type) {
	case 0:
		if (reg & 0x6000) {
			printf("Synchronous parity error\n");
			if (((reg >> 2) & 7) == 4)
				panic("parity error during table walk");
			else {
				printf("Attempting recovery..\n");
				transient = p4m35_parerr_reset(addr) != -1;
				ctx = mmu_getctx();
				pte = mmu_probe(addr);
				printf(" ctx=0x%x vaddr=0x%x pte=0x%x transient=%d\n",
				    ctx, addr, pte, transient);
				if (p4m35_parerr_recover(addr, ptep, transient) == -1)
					panic("unrecoverable parity error");
			}
			printf("System operation can continue.\n");
		} else {
			ctx = mmu_getctx();
			pte = mmu_probe(addr);
			printf("Non-parity Synchronous memory error\n");
			printf(" ctx=0x%x vaddr=0x%x pte=0x%x fsr=0x%x\n",
			    ctx, addr, pte, reg);
			panic("sync memory error");
		}
		break;
	case 1:
		printf("Asynchronous memory error\n");
		printf("addr=0x%x reg=0x%x\n", addr, reg);
		panic("async memory error");
		break;
	}
}

static unsigned int	parity_pattern[] = {
	0xaaaaaaaa, 0x55555555,
	0x01010101, 0x02020202, 0x04040404, 0x08080808,
	0x10101010, 0x20202020, 0x40404040, 0x80808080,
	0x7f7f7f7f, 0xbfbfbfbf, 0xdfdfdfdf, 0xefefefef,
	0xf7f7f7f7, 0xfbfbfbfb, 0xfdfdfdfd, 0xfefefefe,
	0xffffffff, 0
};

/*
 * Write and read back the patterns at a physical address; -1 if one of
 * them fails.
 */
int
p4m35_parerr_reset(addr)
	unsigned int	addr;
{
	register unsigned int	*p;
	register int		errors;

	errors = 0;
	memerr_disable();
	for (p = parity_pattern; *p; p++) {
		stphys(addr, *p);
		if (ldphys(addr) != *p) {
			printf("Parity error at 0x%x with pattern 0x%x\n",
			    addr, *p);
			errors++;
		}
	}
	memerr_init();
	if (errors)
		errors = -1;
	printf("Parity error at %x is %s.\n", addr,
	    errors ? "permanent" : "transient");
	return (errors);
}

int
p4m35_parerr_recover(addr, pte, transient)
	unsigned int	addr;
	int		*pte;
	int		transient;
{
}
