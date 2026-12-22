/*
 * Copyright (c) 1999 Apple Computer, Inc. All rights reserved.
 *
 * @APPLE_LICENSE_HEADER_START@
 * 
 * "Portions Copyright (c) 1999 Apple Computer, Inc.  All Rights
 * Reserved.  This file contains Original Code and/or Modifications of
 * Original Code as defined in and that are subject to the Apple Public
 * Source License Version 1.0 (the 'License').  You may not use this file
 * except in compliance with the License.  Please obtain a copy of the
 * License at http://www.apple.com/publicsource and read it before using
 * this file.
 * 
 * The Original Code and all software distributed under the License are
 * distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
 * EXPRESS OR IMPLIED, AND APPLE HEREBY DISCLAIMS ALL SUCH WARRANTIES,
 * INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.  Please see the
 * License for the specific language governing rights and limitations
 * under the License."
 * 
 * @APPLE_LICENSE_HEADER_END@
 */

/* Modified 2026-12-19: see 07_kernel/MODIFICATIONS.md */

/*
 * Copyright (c) 1992, 1993, 1994 NeXT Computer, Inc.
 *
 * Early machine initialization.
 *
 * HISTORY
 *
 * 20 May 1992 ? at NeXT
 *	Created.
 */

/*
 * NeXTMach next/machargs.c:
 * Copyright (c) 1987, 1988 NeXT, Inc.
 */

/*
 * sparc_init.c -- SPARC machine start, boot flags and arguments, and the
 * delay loop values (OPENSTEP 4.2 SPARC kernel): text [0xf00a32fc,
 * 0xf00a3e40), __data [0xf0119268, 0xf0119380), __bss [0xf013155c,
 * 0xf0131560).
 *
 * Reconstructed for this project (D024, D237; plans 1027 and 1028; D365,
 * D366): the bodies are written to the original SPARC bytes.  The notices
 * above are kept because some parts have or come near to the text of these
 * files:
 *	getargs(), isargsep(), argstrcpy() and getval(): NeXTMach mk-108.1
 *	next/machargs.c, through the i386 i386_init.c of this project;
 *	Darwin 0.1 machdep/i386/i386_init.c has them too;
 *	the kernargs table and NBOOTFILE: the two-field form of the Darwin
 *	file;
 *	clear_bss(): zero_fill_data() of the Darwin file;
 *	setup_slot(): machine_configure() of the Darwin file.
 * For the other functions no common run of lines with the reference files
 * was found.
 *
 * setup_modfunc(), text_end(), clear_bss() and setup_slot() (0xf00a3740,
 * 0xf00a377c, 0xf00a379c, 0xf00a3804) have no symbol in the original.
 * The file name, these four names and the structure, field, macro and
 * variable names are provisional.
 * The division of [0xf00a32fc, 0xf00a5308) into sparc_init.c,
 * srmmu_init.c and rmap.c is the user choice (D366); sparc_init.c joined
 * with srmmu_init.c, or srmmu_init.c joined with rmap.c, gives the same
 * bytes.
 */

#import <mach/mach_types.h>
#import <mach/machine.h>
#import <sys/types.h>
#import <sys/reboot.h>
#import <kern/mach_header.h>
#import <vm/vm_page.h>
#import <vm/pmap.h>

#define	PG_SHIFT	12
#define	PG_SIZE		(1 << PG_SHIFT)

#define	RB_NOFP_ARG	0x00200000		/* boothowto: the 'f' flag */
#define	NBOOTFILE	64

/* what the boot program leaves for the kernel */
struct kernboot {
	short		kb_version;		/* 0x0 */
	char		kb_string[178];		/* 0x2 */
	char		kb_file[53364];		/* 0xb4 */
};

/* the services of the boot program */
struct bootops {
	int		bo_version;		/* 0x0 */
	int		bo_w1;			/* 0x4 */
	struct bootmem	*bo_mem;		/* 0x8 */
	int		bo_w3[4];		/* 0xc */
	caddr_t		(*bo_alloc)();		/* 0x1c */
	int		bo_w8[3];		/* 0x20 */
	int		(*bo_quiesce)();	/* 0x2c */
	int		(*bo_getproplen)();	/* 0x30 */
	int		(*bo_getprop)();	/* 0x34 */
	int		bo_w14;			/* 0x38 */
	struct kernboot	*bo_kernboot;		/* 0x3c */
	int		bo_symsize;		/* 0x40 */
};

struct machinfo {
	int		mi_type;		/* 0x0 */
	char		*mi_name;		/* 0x4 */
	u_int		mi_nmods;		/* 0x8 */
	int		mi_niommu;		/* 0xc */
	int		mi_w4;			/* 0x10 */
};

struct modinfo {
	int		mi_type;		/* 0x0 */
	char		*mi_name;		/* 0x4 */
	int		mi_mid;			/* 0x8 */
	int		mi_w3;			/* 0xc */
	int		mi_nmmus;		/* 0x10 */
	int		mi_mmu_splitid;		/* 0x14 */
	int		mi_ncaches;		/* 0x18 */
	int		mi_cache_splitid;	/* 0x1c */
	int		mi_cache_physical;	/* 0x20 */
	int		mi_cache_wthru;		/* 0x24 */
	int		mi_cache_linesize;	/* 0x28 */
	int		mi_cache_nlines;	/* 0x2c */
	int		mi_cache_assoc;		/* 0x30 */
	int		mi_coherent;		/* 0x34 */
	u_int		mi_mmu_nctx;		/* 0x38 */
	int		mi_w15;			/* 0x3c */
	int		mi_sparcversion;	/* 0x40 */
	int		mi_bcopy;		/* 0x44 */
	int		mi_w18[7];		/* 0x48 */
	int		mi_ecache_linesize;	/* 0x64 */
	int		mi_ecache_nlines;	/* 0x68 */
	int		mi_ecache_assoc;	/* 0x6c */
	int		mi_ecache_parity;	/* 0x70 */
};

extern struct bootops	*bootops;
extern struct kernboot	static_KERNBOOTSTRUCT;
extern struct machinfo	mach_info;
extern struct modinfo	mod_info[];
extern int		boothowto;
extern char		init_args[];
extern int		nbuf;
extern int		fix_user_alignment;
extern caddr_t		pmsgbuf;

extern void		srmmu_init();

int		a_head[2];
int		a_tail[2];
char		boot_file[NBOOTFILE + 1];
int		cpu;
int		ctxtab_align;
char		*end;
char		*etext;
struct mem_region	mem_region[64];
u_int		mem_size;
int		num_regions;
char		rootdevice[8];
u_int		*utimersp;
int		vac_linesize;
int		vac_mode;
int		vac_nlines;
int		vac_pglines;
vm_offset_t	virtual_avail, virtual_end;

static int	maxmem;			/* in kilobytes from the boot arguments, then in bytes */

struct kernargs {
	char		*name;
	int		*i_ptr;
} kernargs[] = {
	{ "nbuf",	&nbuf },
	{ "rootdev",	(int *)rootdevice },
	{ "maxmem",	&maxmem },
	{ "fat",	&fix_user_alignment },
	{ 0,		0 },
};

int		small_4m = 0;
int		no_vme = 0;
int		no_mix = 0;
int		tlb_holds_ptps = 0;
int		hat_cachesync_bug = 0;
int		use_cache = 1;
int		use_page_coloring = 1;
int		use_mix = 1;
int		use_vik_prefetch = 0;
int		use_mxcc_prefetch = 1;
int		use_table_walk = 1;
int		use_store_buffer = 1;
int		use_ic = 1;
int		use_dc = 1;
int		use_ec = 1;
int		use_pe = 1;
int		use_multiple_cmd = 1;
int		use_rdref_only = 0;
int		vac_copyback = 1;
int		do_pg_coloring = 0;
int		bcopy_res = -1;
int		use_bcopy = 0;
int		bcopy_cnt = 0;
int		bzero_cnt = 0;
u_int		nctxs = 0;
int		nswctxs = 0;
int		vac_size = 0;
int		Cpudelay = 0;
int		cpudelay = 0;
int		dvmasize = 0xff;
int		shm_alignment = 0;
int		nmod = 1;
int		cache = 0;
int		vac = 0;
int		iom = 0;
int		bcopy_buf = 0;
int		cpuid = 0;
int		debug_msg = 0;

static void	setup_modfunc();
static char	*text_end();
static void	clear_bss();
static void	setup_slot();
void		setcpudelay();

void
bootflags()
{
	getargs(static_KERNBOOTSTRUCT.kb_string);
	if (boothowto & RB_HALT) {
		prom_printf("halted by -h flag\n");
		prom_enter_mon();
	}
}

void
sparc_init()
{
	struct modinfo	*mi;
	int		i;

	clear_bss();
	if (bootops->bo_kernboot)
		bcopy(bootops->bo_kernboot, &static_KERNBOOTSTRUCT, sizeof (struct kernboot));

	end = (char *)getlastaddr();
	end += bootops->bo_symsize;
	etext = text_end();

	prom_init("NeXTSTEP");
	map_wellknown_devices();
	fill_machinfo();
	fill_hostidinfo();
	setcputype();
	setup_modfunc(mach_info.mi_type);
	cpu = mach_info.mi_type;
	mi = &mod_info[0];
	setcpudelay();

	if (mi->mi_ncaches) {
		if (mi->mi_cache_physical) {
			if (mi->mi_ecache_linesize)
				cache = 3;
			else
				cache = 2;
		} else {
			cache = 1;
			vac = 1;
		}
	}
	iom = mach_info.mi_niommu;
	bcopy_buf = mi->mi_bcopy;
	if (nctxs == 0) {
		nctxs = mi->mi_mmu_nctx;
		if (nctxs > 4096)
			nctxs = 4096;
	}
	if (vac) {
		vac_linesize = mi->mi_cache_linesize;
		vac_nlines = mi->mi_cache_nlines;
		vac_pglines = PG_SIZE / vac_linesize;
		vac_size = vac_nlines * vac_linesize;
	}
	if (bcopy_buf) {
		if (use_bcopy)
			bcopy_res = 0;
		else
			bcopy_res = -1;
	}
	init_mon_clock();
	splzs();
	bootflags();

	if (page_size == 0)
		page_size = 8192;
	vm_set_page_size();

	if (maxmem)
		maxmem <<= 10;
	srmmu_init(maxmem);
	maxmem = mem_size;

	if (vac) {
		if (use_cache) {
			vac_mode = 0;
			vac_init();
			cache_on();
			setcpudelay();
			shm_alignment = vac_size;
		} else {
			cache = 0;
			vac = 0;
			setcpudelay();
			shm_alignment = PG_SIZE;
		}
	} else {
		if (use_cache) {
			vac_init();
			setcpudelay();
			if (no_mix == 0) {
				if (use_mix)
					bpt_reg(0x1000, 0);
				else
					bpt_reg(0, 0x1000);
			}
		} else {
			vac = 0;
			cache = 0;
		}
		shm_alignment = PG_SIZE;
	}

	if (debug_msg)
		print_debug_msg();

	for (i = 0; i < nmod; i++) {
		a_head[i] = 63;
		a_tail[i] = 63;
	}
	for (i = 0; i < mach_info.mi_nmods; i++)
		;
	setup_slot();

	pmap_bootstrap(mem_region, num_regions, &virtual_avail, &virtual_end);
	start_mon_clock();
	memerr_init();
	pmsgbuf = (caddr_t)vm_alloc_from_regions(round_page(PG_SIZE), PG_SIZE);
}

static void
setup_modfunc(type)
	int	type;
{
	switch (type) {
	case 0x72:
		p4m50_sys_setfunc();
		break;
	case 0x80:
		p4m35_sys_setfunc();
		break;
	}
	init_all_fsr();
}

static char *
text_end()
{
	struct segment_command	*sgp;

	sgp = getsegbyname("__TEXT");
	return ((char *)(sgp->vmaddr + sgp->vmsize));
}

static void
clear_bss()
{
	struct segment_command	*sgp;
	struct section		*sp;

	sgp = getsegbyname("__DATA");
	if (sgp) {
		for (sp = firstsect(sgp); sp; sp = nextsect(sgp, sp))
			if (sp->flags & S_ZEROFILL)
				bzero(sp->addr, sp->size);
	}
}

static void
setup_slot()
{
	fpu_probe();
	machine_slot[0].is_cpu = TRUE;
	machine_slot[0].running = TRUE;
	machine_slot[0].cpu_type = CPU_TYPE_SPARC;
	/*
	 * The original reads mi_type here and stores the same subtype whatever
	 * it is.  A switch on at least three separate values gives its bytes;
	 * which values it had is not known.
	 */
	switch (mod_info[0].mi_type) {
	case 1:
	case 3:
	case 5:
		machine_slot[0].cpu_subtype = CPU_SUBTYPE_SPARC_ALL;
		break;
	default:
		machine_slot[0].cpu_subtype = CPU_SUBTYPE_SPARC_ALL;
		break;
	}
}

#define	NUM	0
#define	STR	1

getargs(char *args)
{
	char		*cp, c;
	struct kernargs *kp;
	struct kernboot *kb = &static_KERNBOOTSTRUCT;
	int i;
	int val;

	strncpy(boot_file, kb->kb_file, NBOOTFILE);

	if (*args == 0) return 1;

	while(isargsep(*args)) args++;

	while (*args)
	{
		if (*args == '-')
		{
			char *ia = init_args;

			argstrcpy(args, init_args);
			do {
				switch (*ia) {
				    case 'a':
					boothowto |= RB_ASKNAME;
					break;
				    case 's':
					boothowto |= RB_SINGLE;
					break;
				    case 'd':
					boothowto |= RB_KDB;
					break;
				    case 'f':
					boothowto |= RB_NOFP_ARG;
					break;
				    case 'h':
					boothowto |= RB_HALT;
					break;
				}
			} while (*ia && !isargsep(*ia++));
		}
		else
		{
			cp = args;
			while (!isargsep (*cp) && *cp != '=')
				cp++;
			if (*cp != '=')
				goto gotit;

			c = *cp;
			for(kp=kernargs;kp->name;kp++) {
				i = cp-args;
				if (strncmp(args, kp->name, i))
					continue;
				while (isargsep (*cp))
					cp++;
				if (*cp == '=' && c != '=') {
					args = cp+1;
					goto gotit;
				}

				switch (getval(cp, &val))
				{
					case NUM:
						*kp->i_ptr = val;
						break;
					case STR:
						argstrcpy(++cp, kp->i_ptr);
						break;
				}
				goto gotit;
			}
		}
gotit:
		/* Skip over current arg */
		while(!isargsep(*args)) args++;

		/* Skip leading white space (catch end of args) */
		while(*args && isargsep(*args)) args++;
	}

	return 0;
}

isargsep(c)
char c;
{
	if (c == ' ' || c == '\0' || c == '\t' || c == ',')
		return(1);
	else
		return(0);
}

argstrcpy(from, to)
char *from, *to;
{
	int i = 0;

	while (!isargsep(*from)) {
		i++;
		*to++ = *from++;
	}
	*to = 0;
	return(i);
}

getval(s, val)
register char *s;
int *val;
{
	register unsigned radix, intval;
	register unsigned char c;
	int sign = 1;

	if (*s == '=') {
		s++;
		if (*s == '-')
			sign = -1, s++;
		intval = *s++-'0';
		radix = 10;
		if (intval == 0)
			switch(*s) {

			case 'x':
				radix = 16;
				s++;
				break;

			case 'b':
				radix = 2;
				s++;
				break;

			case '0': case '1': case '2': case '3':
			case '4': case '5': case '6': case '7':
				intval = *s-'0';
				s++;
				radix = 8;
				break;

			default:
				if (!isargsep(*s))
					return (STR);
			}
		for(;;) {
			if (((c = *s++) >= '0') && (c <= '9'))
				c -= '0';
			else if ((c >= 'a') && (c <= 'f'))
				c -= 'a' - 10;
			else if ((c >= 'A') && (c <= 'F'))
				c -= 'A' - 10;
			else if (isargsep(c))
				break;
			else
				return (STR);
			if (c >= radix)
				return (STR);
			intval *= radix;
			intval += c;
		}
		*val = intval * sign;
		return (NUM);
	}
	*val = 1;
	return (NUM);
}

/*
 * Find how far the two delay loops must turn: Cpudelay for us_spin(),
 * cpudelay as a shift.
 */
void
setcpudelay()
{
	u_int	limit = 50 << 10;
	u_int	usec = 50;
	u_int	start, stop;
	int	s, n;

	Cpudelay = 1;
	us_spin(1);
	do {
		Cpudelay <<= 1;
		do {
			s = spl8();
			start = utimersp[1];
			us_spin(usec);
			stop = utimersp[1];
			splx(s);
		} while (stop < start);
		start = stop - start;
	} while (start < limit);

	Cpudelay = (Cpudelay * limit + start) / start;
	if (Cpudelay < 0)
		Cpudelay = 0;
	do {
		s = spl8();
		start = utimersp[1];
		us_spin(usec);
		stop = utimersp[1];
		splx(s);
	} while (stop < start);

	cpudelay = 11;
	do {
		cpudelay--;
		do {
			s = spl8();
			start = utimersp[1];
			n = (usec << 4) >> cpudelay;
			while (--n > 0)
				;
			stop = utimersp[1];
			splx(s);
		} while (stop < start);
		start = stop - start;
	} while (start < limit && cpudelay > 0);
}
