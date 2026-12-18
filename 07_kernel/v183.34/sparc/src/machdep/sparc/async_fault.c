/*
 * machdep/sparc/async_fault.c -- the monitor clock, the user windows kept
 * in the pcb, and the asynchronous faults of the level 15 interrupt.
 *
 * Authored for this project (D024, D237; plans 1025 and 1026; D363,
 * D364): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a5b08, 0xf00a6bec),
 * __data [0xf0119940, 0xf011aea8).
 * flush_user_windows_to_stack() and one path of fix_nc_ecc() return no
 * value, as in the original.
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf00a5308, 0xf00a6e5c) into
 * clock.c, async_fault.c and p4m35_memerr.c is the user choice (D364);
 * async_fault.c joined with p4m35_memerr.c gives the same bytes.
 */

#import <mach/mach_types.h>
#import <mach/exception.h>
#import <sys/user.h>
#import <sys/signal.h>
#import <kern/thread.h>
#import <kernserv/sparc/spl.h>

#undef	simple_lock_try		/* kern/lock.h: always TRUE on one processor */

#define	NAFLT		64		/* asynchronous faults kept per processor */

#define	CLK14		0x80			/* the level 14 clock */

/*
 * The interrupt registers: one page per processor.
 */
struct int_regs {
	struct {
		unsigned int	pending;	/* 0 */
		unsigned int	clear;		/* 4 */
		unsigned int	set;		/* 8 */
		unsigned int	pad[0x3fd];
	}		cpu[4];
};
#define	INTREG		((struct int_regs *)0xfeff4000)

struct trapvec {
	int		instr[4];
};
struct scb {
	struct trapvec	vec[16];
	struct trapvec	interrupt[16];
};

/*
 * An asynchronous fault.
 */
struct async_flt {
	unsigned short	type;			/* 0 */
	unsigned short	subtype;		/* 2 */
	unsigned int	stat;			/* 4 */
	unsigned int	addr0;			/* 8 */
	unsigned int	addr1;			/* 12 */
	unsigned int	err0;			/* 16 */
	unsigned int	err1;			/* 20 */
};
#define	FLT_MODULE	1
#define	FLT_ECC		2
#define	FLT_MTOS	4

/*
 * The pcb words used here (as in trap.c).
 */
struct flt_pcb {
	int		pcb_w0[4];		/* 0 */
	int		pcb_wbuf[8][16];	/* 16 */
	char		*pcb_spbuf[8];		/* 528 */
	int		pcb_wbcnt;		/* 560 */
};

extern int	cpuid, cpu;
extern int	mod_info[];
extern int	a_head[], a_tail[];
extern struct scb	scb;
extern struct trapvec	kclock14_vec, mon_clock14_vec;

extern int	printf();
extern void	panic();
extern int	spl8();
extern int	copyout();
extern void	bcopy();
extern void	pmap_change_prot();
extern void	flush_user_windows();
extern void	exception();
extern void	psignal();
extern void	prom_stopcpu();
extern int	prom_nextnode(), prom_getprop();
extern unsigned int	get_efsr_vaddr(), get_efar0_vaddr(), get_efar1_vaddr();
extern void	mmu_log_module_err(), mmu_getasyncflt();
extern int	mmu_chk_wdreset(), vac_parity_chk_dis();
extern char	*strcpy();
extern int	strcmp();

extern int	set_clk_mode();
extern void	write_scb_int();
extern void	l15_ecc_async_flt(), l15_mts_async_flt(), l15_mod_async_flt();
extern void	handle_aflt(), log_mtos_err(), log_ce_mem_err(), log_ue_mem_err(), log_mem_err();
extern int	fix_nc_ecc();

char	mon_clock_on = 0;

/*
 * Keep the kernel's level 14 vector and turn the level 14 clock off.
 */
void
init_mon_clock()
{
	kclock14_vec = scb.interrupt[14];
	mon_clock_on = 0;
	set_clk_mode(0, CLK14);
}

void
start_mon_clock()
{
	if (!mon_clock_on) {
		mon_clock_on = 1;
		write_scb_int(14, &mon_clock14_vec);
		set_clk_mode(CLK14, 0);
	}
}

void
stop_mon_clock()
{
	if (mon_clock_on) {
		mon_clock_on = 0;
		set_clk_mode(0, CLK14);
		write_scb_int(14, &kclock14_vec);
	}
}

/*
 * Write the trap vector of an interrupt level.
 */
void
write_scb_int(level, vec)
	register int		level;
	register struct trapvec	*vec;
{
	register int	s;

	s = spl8();
	pmap_change_prot(&scb.interrupt[level], 7);
	scb.interrupt[level] = *vec;
	pmap_change_prot(&scb.interrupt[level], 1);
	(void) splx(s);
}

/*
 * Copy the user windows kept in the pcb to the user stack.
 */
int
flush_user_windows_to_stack()
{
	register struct flt_pcb	*pcb = (struct flt_pcb *)active_threads[0]->pcb;
	register int		i, j;
	register char		*sp;

	flush_user_windows();
	i = pcb->pcb_wbcnt;
	while (i > 0) {
		i--;
		sp = pcb->pcb_spbuf[i];
		if (((int)sp & 7) == 0 &&
		    copyout(pcb->pcb_wbuf[i], sp, 64) == 0) {
			pcb->pcb_wbcnt--;
			for (j = i; j < pcb->pcb_wbcnt; j++) {
				pcb->pcb_spbuf[j] = pcb->pcb_spbuf[j + 1];
				bcopy(pcb->pcb_wbuf[j + 1], pcb->pcb_wbuf[j], 64);
			}
		}
	}
}

int	nofault = 0;
int	pokefault = 0;
int	module_error = 0;
int	system_fatal = 0;
int	log_ce_error = 0;
struct async_flt	a_flts[1][NAFLT];
struct async_flt	sys_fatal_flt;

/*
 * Handle the asynchronous faults kept for this processor.
 */
int
process_aflt()
{
	register unsigned int		stat, addr0, addr1;
	register int			corrected;

	corrected = 0;
	while (a_head[cpuid] != a_tail[cpuid]) {
		a_tail[cpuid] = (a_tail[cpuid] + 1) & (NAFLT - 1);
		stat = a_flts[cpuid][a_tail[cpuid]].stat;
		addr0 = a_flts[cpuid][a_tail[cpuid]].addr0;
		addr1 = a_flts[cpuid][a_tail[cpuid]].addr1;
		switch (a_flts[cpuid][a_tail[cpuid]].type) {
		case FLT_ECC:
			if (stat & 1)
				corrected = 1;
			log_mem_err(stat, addr0, addr1, 0);
			if (stat & 8) {
				if (fix_nc_ecc(stat, addr0, addr1) == -1) {
					printf("AFSR = 0x%x, ", stat);
					printf("AFAR0 = 0x%x, AFAR1 = 0x%x\n",
					    addr0, addr1);
					panic("Asynchronous fault");
				}
			}
			break;
		case FLT_MTOS:
			printf("M-to-S Asynchronous fault ");
			printf("due to user write - non-fatal\n");
			log_mtos_err(stat, addr0);
			psignal(u.u_procp, SIGBUS);
			exception(EXC_BAD_ACCESS, 777, addr0);
			break;
		}
		if (!corrected)
			printf("AFSR = 0x%x, AFAR0 = 0x%x, AFAR1 = 0x%x\n",
			    stat, addr0, addr1);
		else if (log_ce_error)
			printf("AFSR = 0x%x, AFAR0 = 0x%x, AFAR1 = 0x%x\n",
			    stat, addr0, addr1);
		corrected = 0;
		log_ce_error = 0;
	}
	return (1);
}

/*
 * The level 15 interrupt of the sun4m: "sipr" is the system interrupt
 * pending register.
 */
void
sun4m_l15_async_fault(sipr)
	unsigned int	sipr;
{
	register unsigned int	stat, addr0, addr1, err0, err1, type;

	if (nofault)
		pokefault = 1;
	if ((sipr & 0x78000000) == 0) {
		printf("Level 15 Error: Watchdog Reset\n");
		prom_stopcpu(0);
	}
	if (sipr & 0x10000000)
		l15_ecc_async_flt();
	if (sipr & 0x20000000)
		l15_mts_async_flt();
	if (sipr & 0x40000000)
		(void) simple_lock_try(&module_error);
	if (module_error)
		l15_mod_async_flt();
	if (!nofault && system_fatal) {
		stat = sys_fatal_flt.stat;
		addr0 = sys_fatal_flt.addr0;
		addr1 = sys_fatal_flt.addr1;
		err0 = sys_fatal_flt.err0;
		err1 = sys_fatal_flt.err1;
		type = sys_fatal_flt.type;
		printf("fatal system fault: sipr=%x\n", sipr);
		switch (type) {
		case FLT_MODULE:
			printf("Async Fault from module: ");
			printf("afsr=%x afar=%x\n", stat, addr0);
			mmu_log_module_err(stat, addr0, err0, err1);
			break;
		case FLT_ECC:
			log_ce_error = 1;
			log_mem_err(stat, addr0, addr1, 0);
			printf("Control Registers:\n");
			printf("\tefsr = 0x%x, efar0 = 0x%x ", stat, addr0);
			printf("efar1 = 0x%x\n", addr1);
			panic("memory error");
			/* FALLTHROUGH */
		case FLT_MTOS:
			printf("Async Fault from M-to-S: ");
			printf("afsr=%x afar=%x\n", stat, addr0);
			log_mtos_err(stat, addr0);
			break;
		default:
			printf("Unknown Fault type %d; ", type);
			printf("afsr=%x afar=%x,%x\n", stat, addr0, addr1);
			break;
		}
		panic("Fatal Asynchronous Fault\n");
		system_fatal = 0;
	}
}

#define	REG(a)		(*(unsigned int *)(a))

/*
 * The level 15 interrupt of the p4m35.
 */
void
p4m35_l15_async_fault()
{
	register unsigned int	stat, addr, mfsr, mfar;

	if ((REG(0xfeff8000) & 0x40000000) == 0)
		panic("unknown level-15 interrupt");
	if (pokefault == -1) {
		pokefault = 1;
		return;
	}
	mfar = REG(0xfefea054);
	mfsr = REG(0xfefea050);
	if (mfsr & 0x80000000) {
		printf("Async memory fault mfsr=0x%x mfar=0x%x\n", mfsr, mfar);
		panic("async memory fault");
	}
	stat = REG(0xfefea000);
	addr = REG(0xfefea004);
	if (stat & 0x80000000) {
		printf("Async fault afsr=0x%x afar=0x%x\n", stat, addr);
		panic("async hardware fault");
	}
	panic("unknown async fault");
}

#define	SET_FATAL(t, st, s, a0, a1, e0, e1)				\
	{								\
		sys_fatal_flt.type = (t);				\
		sys_fatal_flt.subtype = (st);				\
		sys_fatal_flt.stat = (s);				\
		sys_fatal_flt.addr0 = (a0);				\
		sys_fatal_flt.addr1 = (a1);				\
		sys_fatal_flt.err0 = (e0);				\
		sys_fatal_flt.err1 = (e1);				\
	}

/*
 * A memory (ECC) error.
 */
void
l15_ecc_async_flt()
{
	register unsigned int	stat, addr0, addr1;
	register unsigned int	subtype = 0, err0 = 0, err1 = 0;

	stat = get_efsr_vaddr();
	addr0 = get_efar0_vaddr();
	addr1 = get_efar1_vaddr();
	REG(0xfefef008) = 0;
	if (nofault)
		return;
	if (cpu == 114 && (stat & 0x20002)) {
		if (simple_lock_try(&system_fatal) == 0)
			SET_FATAL(FLT_ECC, subtype, stat, addr0, addr1, err0, err1);
		return;
	}
	if (stat & 8) {
		if (addr0 & 0x8000000) {
			if (simple_lock_try(&system_fatal) == 0)
				SET_FATAL(FLT_ECC, subtype, stat, addr0, addr1, err0, err1);
		} else
			handle_aflt(cpuid, FLT_ECC, stat, addr0, addr1);
	} else if (stat & 1)
		handle_aflt(cpuid, FLT_ECC, stat, addr0, addr1);
	else {
		if (simple_lock_try(&system_fatal) == 0)
			SET_FATAL(FLT_ECC, subtype, stat, addr0, addr1, err0, err1);
	}
}

/*
 * An error of a write from the M-bus to the S-bus.
 */
void
l15_mts_async_flt()
{
	register unsigned int	stat, addr;

	stat = REG(0xfefea000);
	REG(0xfefea000) = 0;
	addr = REG(0xfefea004);
	if (nofault)
		return;
	if (stat & 0x1080000) {
		if (simple_lock_try(&system_fatal) == 0)
			SET_FATAL(FLT_MTOS, 0, stat, addr, 0, 0, 0);
	} else
		handle_aflt(cpuid, FLT_MTOS, stat, addr, 0);
}

/*
 * An error of a processor module.
 */
void
l15_mod_async_flt()
{
	unsigned int		flt[4];
	register unsigned int	stat, addr0;
	register unsigned int	addr1 = 0, err0 = 0, err1 = 0;
	register int		stop, parity;

	if (mmu_chk_wdreset())
		prom_stopcpu(0);
	mmu_getasyncflt(flt);
	stop = 1;
	switch (mod_info[0]) {
	case 64:
		stop = 0;
		break;
	case 65:
		stat = flt[2];
		if (stat != -1 && (stat & 0x2000000)) {
			addr0 = flt[3];
			parity = vac_parity_chk_dis(flt[0], stat);
			if (!nofault || parity) {
				if (simple_lock_try(&system_fatal) == 0)
					SET_FATAL(FLT_MODULE, 0, stat, addr0, addr1, err0, err1);
			}
			stop = 0;
		}
		break;
	default:
		stat = flt[0];
		if (stat & 1) {
			addr0 = flt[1];
			if (!nofault && simple_lock_try(&system_fatal) == 0)
				SET_FATAL(FLT_MODULE, 0, stat, addr0, addr1, err0, err1);
			stop = 0;
		}
		stat = flt[2];
		if (stat != -1 && (stat & 1)) {
			addr0 = flt[3];
			if (!nofault && simple_lock_try(&system_fatal) == 0)
				SET_FATAL(FLT_MODULE, 1, stat, addr0, addr1, err0, err1);
			stop = 0;
		}
		break;
	}
	if (stop)
		prom_stopcpu(0);
}

/*
 * Send or clear a directed interrupt.
 */
void
send_dirint(cpuid, level)
	int	cpuid, level;
{
	INTREG->cpu[cpuid].set = 1 << (level + 16);
}

void
clr_dirint(cpuid, level)
	int	cpuid, level;
{
	INTREG->cpu[cpuid].clear = 1 << (level + 16);
}

/*
 * Keep an asynchronous fault for process_aflt() and send the interrupt
 * that handles it.
 */
void
handle_aflt(cpuid, type, stat, addr0, addr1)
	int		cpuid, type;
	unsigned int	stat, addr0, addr1;
{
	register unsigned short	head;

	a_head[cpuid] = (a_head[cpuid] + 1) & (NAFLT - 1);
	head = a_head[cpuid];
	if (head == a_tail[cpuid])
		panic("Overflow of asynchronous faults.\n");
	a_flts[cpuid][head].type = type;
	a_flts[cpuid][head].stat = stat;
	a_flts[cpuid][head].addr0 = addr0;
	a_flts[cpuid][head].addr1 = addr1;
	send_dirint(cpuid, 12);
}

char	*nameof_siz[] = {
	"byte", "short", "word", "double",
	"quad", "line", "[siz=6]", "[siz=7]"
};
char	*nameof_ssiz[] = {
	"word", "byte", "short", "[siz=3]",
	"quad", "line", "[siz=6]", "double"
};

/*
 * Print what an M-to-S fault status says.
 */
void
log_mtos_err(stat, addr)
	register unsigned int	stat, addr;
{
	if (stat & 0x80000)
		printf("\tMultiple Errors\n");
	if (stat & 0x1000000)
		printf("\tError during Supv mode cycle\n");
	else
		printf("\tError during User mode cycle\n");
	if (stat & 0x40000000)
		printf("\tLate Error\n");
	if (stat & 0x20000000)
		printf("\tTimeout Error\n");
	if (stat & 0x10000000)
		printf("\tBus Error\n");
	printf("\tRequested transaction: %s%s at %x:%x for mid %x\n",
	    (stat & 0x1000000) ? "supv " : "user ",
	    nameof_siz[(stat >> 25) & 7], stat & 15, addr, (stat >> 20) & 15);
	printf("\tSpecific cycle: %s at %x:%x\n",
	    nameof_ssiz[(stat & 0xe00) >> 9], stat & 15,
	    (addr & ~31) | ((stat >> 12) & 31));
}

/*
 * What an ECC syndrome says: data bit 0-63, check bit 64-71, or 72-75 for
 * two, three, four and more bits (the original's 256 bytes).
 */
char	ecc_syndrome_tab[] = {
	76, 64, 65, 72, 66, 72, 72, 73, 67, 72, 72, 73, 72, 73, 73, 74,
	68, 72, 72, 32, 72, 57, 75, 72, 72, 37, 49, 72, 40, 72, 72, 44,
	69, 72, 72, 33, 72, 61, 4, 72, 72, 75, 53, 72, 45, 72, 72, 41,
	72, 0, 1, 72, 10, 72, 72, 75, 15, 72, 72, 75, 72, 73, 73, 72,
	70, 72, 72, 42, 72, 59, 39, 72, 72, 75, 51, 72, 34, 72, 72, 46,
	72, 25, 29, 72, 27, 74, 72, 75, 31, 72, 74, 75, 72, 75, 75, 72,
	72, 75, 36, 72, 7, 72, 72, 54, 75, 72, 72, 62, 72, 48, 56, 72,
	73, 72, 72, 75, 72, 75, 22, 72, 72, 18, 75, 72, 73, 72, 72, 75,
	71, 72, 72, 47, 72, 63, 75, 72, 72, 6, 55, 72, 35, 72, 72, 43,
	72, 5, 75, 72, 75, 72, 72, 50, 38, 72, 72, 58, 72, 52, 60, 72,
	72, 17, 21, 72, 19, 74, 72, 75, 23, 72, 74, 75, 72, 75, 75, 72,
	73, 72, 72, 75, 72, 75, 30, 72, 72, 26, 75, 72, 73, 72, 72, 75,
	72, 8, 13, 72, 2, 72, 72, 73, 3, 72, 72, 73, 72, 75, 75, 72,
	73, 72, 72, 73, 72, 75, 16, 72, 72, 20, 75, 72, 75, 72, 72, 75,
	73, 72, 72, 73, 72, 75, 24, 72, 72, 28, 75, 72, 75, 72, 72, 75,
	74, 12, 9, 72, 14, 72, 72, 75, 11, 72, 72, 75, 72, 75, 75, 74
};

struct ce_simm {
	char		name[8];
	unsigned int	count;
}	mem_ce_simm[256] = { 0 };

/*
 * A corrected ECC error: count it for its SIMM and print it when asked.
 */
void
log_ce_mem_err(efsr, efar0, efar1, func)
	register unsigned int	efsr, efar0, efar1;
	register char		*(*func)();
{
	register int		size, offset, i;
	register unsigned int	syndrome, dw;
	register char		*simm;

	size = (efar0 & 0x700) >> 8;
	syndrome = ecc_syndrome_tab[(efsr & 0xff00) >> 8];
	dw = (efsr & 0xf0) >> 4;
	switch (size) {
	case 4:
	case 5:
		offset = dw * 8;
		break;
	default:
		offset = 0;
		break;
	}
	efar1 &= ~7;
	if (syndrome < 72) {
		if (syndrome < 64)
			offset += 7 - (syndrome >> 3);
		else
			offset += 7 - (syndrome & 7);
		simm = (*func)(efar1 + offset, efar0 & 15);
		if (simm == 0)
			printf("simm decode function failed\n");
	} else {
		for (i = 0; i < 8; i++) {
			simm = (*func)(efar1 + offset + i, efar0 & 15);
			if (simm == 0)
				printf("simm decode function failed\n");
		}
	}
	for (i = 0; i < 256; i++) {
		if (mem_ce_simm[i].name[0] == 0) {
			(void) strcpy(mem_ce_simm[i].name, simm);
			mem_ce_simm[i].count++;
			break;
		}
		if (strcmp(simm, mem_ce_simm[i].name) == 0) {
			if (++mem_ce_simm[i].count > 255) {
				printf("Multiple softerrors: ");
				printf("Seen %x Corrected Softerrors ",
				    mem_ce_simm[i].count);
				printf("from SIMM %s\n", simm);
				printf("Consider replacing the SIMM.\n");
				mem_ce_simm[i].count = 0;
				log_ce_error = 1;
			}
			break;
		}
	}
	if (i >= 256)
		printf("Softerror: mem_ce_simm[] out of space.\n");
	if (log_ce_error) {
		if (syndrome < 72)
			printf("\tCorrected SIMM at: %s\n", simm);
		else
			printf("\tPossible Corrected SIMM at: %s\n", simm);
		printf("\toffset is %d\n", offset);
		if (syndrome < 64)
			printf("\tBit %2d was corrected\n", syndrome);
		else if (syndrome < 72)
			printf("\tECC Bit %2d was corrected\n", syndrome - 64);
		else {
			switch (syndrome) {
			case 72:
				printf("\tTwo bits were corrected\n");
				break;
			case 73:
				printf("\tThree bits were corrected\n");
				break;
			case 74:
				printf("\tFour bits were corrected\n");
				break;
			case 75:
				printf("\tMore than Four bits were corrected\n");
				break;
			}
		}
	}
}

/*
 * An uncorrected ECC error.
 */
void
log_ue_mem_err(efar0, efar1, func)
	register unsigned int	efar0, efar1;
	register char		*(*func)();
{
	register char	*simm;

	simm = (*func)(efar1, efar0 & 15);
	if (simm == 0)
		printf("simm decode function failed\n");
	else
		printf("\tUncorrected SIMM at: %s\n", simm);
}

/*
 * Print a memory error; "uncorrected" when the caller knows it is one.
 */
void
log_mem_err(efsr, efar0, efar1, uncorrected)
	register unsigned int	efsr, efar0, efar1;
	register int		uncorrected;
{
	char	*(*func)();

	if (!uncorrected) {
		if ((efsr & 1) && log_ce_error)
			printf("Softerror: ECC Memory Error Corrected.\n");
		if (efsr & 0x10000)
			printf("\tMultiple errors.\n");
		if (cpu == 114) {
			if (efsr & 0x20000)
				printf("Graphics Error.\n");
			if (efsr & 2)
				printf("Misreferenced Slot Error.\n");
		}
		if (efsr & 8)
			printf("Uncorrectable ECC Memory Error.\n");
	} else
		printf("Uncorrectable ECC Memory Error.\n");
	(void) prom_getprop(prom_nextnode(0), "get-unum", &func);
	if (func == 0)
		printf("no simm decode function available\n");
	else if (!uncorrected && (efsr & 1))
		log_ce_mem_err(efsr, efar0, efar1, func);
	else if (uncorrected || (efsr & 8))
		log_ue_mem_err(efar0, efar1, func);
	if (uncorrected || (efsr & 1) == 0 || log_ce_error)
		printf("\tPhysical Address = %x:%x\n", efar0 & 15, efar1);
}

/*
 * Can an uncorrected error be recovered from?  No.
 */
int
fix_nc_ecc(efsr, efar0, efar1)
	unsigned int	efsr, efar0, efar1;
{
	if (efsr & 0x10000) {
		printf("Multiple ECC Errors\n");
		return (-1);
	}
	if (efar0 & 0x8000000) {
		printf("ECC error recovery: Supervisor mode\n");
		return (-1);
	}
}
