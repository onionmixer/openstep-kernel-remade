/*
 * Mach Operating System
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 */
/*
 * load_return_to_errno follows Darwin 0.1 kernel/bsd/kern/kern_exec.c
 * (plan 1019); its notices are (plan 1020, D358):
 */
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
/* Copyright (c) 1995 NeXT Computer, Inc. All Rights Reserved */
/*
 * Mach Operating System
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 */
/*-
 * Copyright (c) 1982, 1986, 1991, 1993
 *	The Regents of the University of California.  All rights reserved.
 * (c) UNIX System Laboratories, Inc.
 * All or some portions of this file are derived from material licensed
 * to the University of California by American Telephone and Telegraph
 * Co. or Unix System Laboratories, Inc. and are reproduced herein with
 * the permission of UNIX System Laboratories, Inc.
 *
 * Redistribution and use in source and binary forms, with or without
 * modification, are permitted provided that the following conditions
 * are met:
 * 1. Redistributions of source code must retain the above copyright
 *    notice, this list of conditions and the following disclaimer.
 * 2. Redistributions in binary form must reproduce the above copyright
 *    notice, this list of conditions and the following disclaimer in the
 *    documentation and/or other materials provided with the distribution.
 * 3. All advertising materials mentioning features or use of this software
 *    must display the following acknowledgement:
 *	This product includes software developed by the University of
 *	California, Berkeley and its contributors.
 * 4. Neither the name of the University nor the names of its contributors
 *    may be used to endorse or promote products derived from this software
 *    without specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE REGENTS AND CONTRIBUTORS ``AS IS'' AND
 * ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
 * IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
 * ARE DISCLAIMED.  IN NO EVENT SHALL THE REGENTS OR CONTRIBUTORS BE LIABLE
 * FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
 * DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS
 * OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
 * HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
 * LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
 * OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
 * SUCH DAMAGE.
 *
 *	from: @(#)kern_exec.c	8.1 (Berkeley) 6/10/93
 */
/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */
/* end of the notices of plan 1020 */
/* 
 * HISTORY
 * 25-Sep-89  Morris Meyer (mmeyer) at NeXT
 *	NFS 4.0 Changes:  Changed SPAGI to SPAGV.  Removed #include dir.h.
 *
 * 24-Oct-88  Steve Stone (steve) at NeXT
 *	Added Attach trace support.
 *
 * 22-Jul-88  Avadis Tevanian, Jr. (avie) at NeXT
 *	Support for Mach-O files.
 *
 * 19-Apr-88  Avadis Tevanian, Jr. (avie) at NeXT
 *	Removed old history, purged lots of dead code.
 */
 
#import <cputypes.h>

#import <sun_lock.h>

/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.  The Berkeley software License Agreement
 * specifies the terms and conditions for redistribution.
 *
 *	@(#)kern_exec.c	7.1 (Berkeley) 6/5/86
 */

#import <machine/reg.h>
#if	sparc	/* plan 888 (SPARC): SA() and WINDOWSIZE of the SDK header */
#import <architecture/sparc/asm_linkage.h>
#endif	/* plan 888 (SPARC) */

#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/kernel.h>
#import <sys/proc.h>
#import <sys/buf.h>
#import <sys/socketvar.h>	/* SUN_VFS */
#import <sys/vnode.h>		/* SUN_VFS */
#import <sys/pathname.h>	/* SUN_VFS */
#import <sys/file.h>
#import <sys/uio.h>
#import <sys/acct.h>
#import <sys/vfs.h>		/* SUN_VFS */
#import <mach/exception.h>	/* plan 210/291: was sys/exception.h */

#import <sys/signal.h>
#import <kern/task.h>
#import <kern/thread.h>

#import <mach/vm_param.h>	/* plan 210/291: was vm/vm_param.h */
#import <vm/vm_map.h>
#import <vm/vm_object.h>
#import <vm/vnode_pager.h>
#import <vm/vm_kern.h>
#import <vm/vm_user.h>
#import <kern/zalloc.h>

#import <kern/parallel.h>

#import <mach-o/loader.h>	/* plan 210/291: SDK, was sys/loader.h */
#import <mach-o/fat.h>		/* plan 291 */
#import <kern/mfs.h>		/* plan 291: struct vm_info (vnode_size) */
#import <kernserv/c_utils.h>	/* plan 291: ROUND_PTR */

/*
 * plan 291 (authored, D024): load_machfile results, as in
 * 07_kernel/src/kern/mach_loader.c (values as in Darwin 0.1
 * kern/mach_loader.h).
 */
typedef int	load_return_t;

typedef struct _load_result {
	vm_offset_t	mach_header;
	vm_offset_t	entry_point;
	vm_offset_t	user_stack;
	int		thread_count;
	unsigned int
	/* boolean_t */	unixproc	:1,
			dynlinker	:1,
					:0;
} load_result_t;

#define LOAD_SUCCESS		0
#define LOAD_BADARCH		1
#define LOAD_BADMACHO		2
#define LOAD_SHLIB		3
#define LOAD_FAILURE		4
#define LOAD_NOSPACE		5
#define LOAD_PROTECT		6
#define LOAD_RESOURCE		7

extern load_return_t	load_machfile(), fatfile_getarch();
static int		load_return_to_errno();

#import <machine/vmparam.h>

/*
 * exec system call, with and without environments.
 */
struct execa {
	char	*fname;
	char	**argp;
	char	**envp;
};

execv()
{
	((struct execa *)u.u_ap)->envp = NULL;
	u.u_error = execve();
}

execve()
{
	register nc;
	register char *cp;
	register struct execa *uap;
	int na, ne, ucp, ap, cc;
	unsigned len;
	int indir, uid, gid;
	char *sharg;
	char *execnamep;
	struct vnode *vp;
	struct vattr vattr;
	vm_offset_t exec_args;
	struct pathname pn;
#define	SHSIZE	32
	char cfarg[SHSIZE];
	boolean_t		is_fat;			/* plan 291 */
	struct mach_header	*mach_header;
	struct fat_header	*fat_header;
	struct fat_arch		fat_arch;
	load_return_t		lret;
	load_result_t		load_result;
	struct utask		*utask;
	struct posix_proc	*px;			/* plan 291 */
	union {
		char	ex_shell[SHSIZE];  /* #! and name of interpreter */
		struct mach_header	mach_header;
		struct fat_header	fat_header;	/* plan 291 */
	} exdata;

	int resid, error;

	uap = (struct execa *)u.u_ap;
	utask = current_task()->u_address;
	error = pn_get(uap->fname, UIO_USERSPACE, &pn);
	if (error) {
		u.u_error = error;	/* XXX */
  		return(error);
	}
	error = lookuppn(&pn, FOLLOW_LINK, (struct vnode **)0, &vp);
	if (error || vp == 0) {
		pn_free(&pn);
		u.u_error = error;	/* XXX */
		return(error);
	}
	exec_args = 0;
	indir = 0;
	uid = utask->uu_uid;
	gid = utask->uu_gid;
	if (error = VOP_GETATTR(vp, &vattr, utask->uu_cred))
		goto bad;
	if ((vp->v_vfsp->vfs_flag & VFS_NOSUID) == 0) {
		/*
		 *	Can't let setuid things get abused by others
		 *	through the IPC interface
		 */

		if (vattr.va_mode & (VSUID | VSGID)) {
			if (task_secure(current_task())) {
				if (vattr.va_mode & VSUID)
					uid = vattr.va_uid;
				if (vattr.va_mode & VSGID)
					gid = vattr.va_gid;
			}
			else {
				uprintf("%s: privileges disabled because of outstanding IPC access to task\n",
					utask->uu_comm);
			}
		}
	} else if ((vattr.va_mode & VSUID) || (vattr.va_mode & VSGID)) {
		struct pathname tmppn;

		error = pn_get(uap->fname, UIO_USERSPACE, &tmppn);
		if (error)
			goto bad; /* this used to be return; this causes a
					pn_free when pn_get fails  */
		uprintf("%s: Setuid execution not allowed\n", tmppn.pn_buf);
		pn_free(&tmppn);
	}

  again:
	error = check_exec_access(vp);
	if (error)
		goto bad;


	/*
	 * Read in first few bytes of file for segment sizes, magic number:
	 *	407 = plain executable
	 *	410 = RO text
	 *	413 = demand paged RO text
	 * Also an ASCII line beginning with #! is
	 * the file name of a ``shell'' and arguments may be prepended
	 * to the argument list if given here.
	 *
	 * SHELL NAMES ARE LIMITED IN LENGTH.
	 *
	 * ONLY ONE ARGUMENT MAY BE PASSED TO THE SHELL FROM
	 * THE ASCII LINE.
	 */
	exdata.ex_shell[0] = '\0';	/* for zero length files */
	error =
	    vn_rdwr(UIO_READ, vp, (caddr_t)&exdata, sizeof (exdata),
		0, UIO_SYSSPACE, IO_UNIT, &resid);
	if (error)
		goto bad;
#ifndef lint
	/* plan 291: fat binaries (original 0x104e51-0x104ed1) */
	if (resid > sizeof(exdata) - MIN(sizeof(exdata.mach_header),
					 sizeof(exdata.fat_header)) &&
	    exdata.ex_shell[0] != '#') {
		error = ENOEXEC;
		goto bad;
	}
#endif lint
	mach_header = &exdata.mach_header;
	fat_header = &exdata.fat_header;
	if (mach_header->magic == MH_MAGIC)
		is_fat = FALSE;
	else if (fat_header->magic == FAT_MAGIC ||
		 fat_header->magic == FAT_CIGAM)
		is_fat = TRUE;
	else if (mach_header->magic == MH_CIGAM) {
		error = EBADARCH;
		goto bad;
	} else {
		if (exdata.ex_shell[0] != '#' ||
		    exdata.ex_shell[1] != '!' ||
		    indir) {
			error = ENOEXEC;
			goto bad;
		}
		cp = &exdata.ex_shell[2];		/* skip "#!" */
		while (cp < &exdata.ex_shell[SHSIZE]) {
			if (*cp == '\t')
				*cp = ' ';
			else if (*cp == '\n') {
				*cp = '\0';
				break;
			}
			cp++;
		}
		if (*cp != '\0') {
			error = ENOEXEC;
			goto bad;
		}
		cp = &exdata.ex_shell[2];
		while (*cp == ' ')
			cp++;
		execnamep = cp;
		while (*cp && *cp != ' ')
			cp++;
		cfarg[0] = '\0';
		if (*cp) {
			*cp++ = '\0';
			while (*cp == ' ')
				cp++;
			if (*cp)
				bcopy((caddr_t)cp, (caddr_t)cfarg, SHSIZE);
		}
		indir = 1;
		VN_RELE(vp);
		vp = (struct vnode *)0;
		if (error = pn_set(&pn, execnamep))
			goto bad;
		error = lookuppn(&pn, FOLLOW_LINK, (struct vnode **)0, &vp);
		if (error)
			goto bad;
		if (error = VOP_GETATTR(vp, &vattr, u.u_cred))
			goto bad;
		goto again;
	}

	/*
	 * Collect arguments on "file" in swap space.
	 */
	na = 0;
	ne = 0;
	nc = 0;
	cc = 0;
	exec_args = kmem_alloc_wait(kernel_pageable_map, NCARGS);
	cp = (char *) exec_args;	/* running pointer for copy */
	cc = NCARGS;			/* size of exec_args */
	/*
	 * Copy arguments into file in argdev area.
	 */
	if (uap->argp) for (;;) {
		ap = NULL;
		sharg = NULL;
		if (indir && na == 0) {
			sharg = pn.pn_buf;
			ap = (int)sharg;
			uap->argp++;		/* ignore argv[0] */
		} else if (indir && (na == 1 && cfarg[0])) {
			sharg = cfarg;
			ap = (int)sharg;
		} else if (indir && (na == 1 || na == 2 && cfarg[0]))
			ap = (int)uap->fname;
		else if (uap->argp) {
			ap = fuword((caddr_t)uap->argp);
			uap->argp++;
		}
		if (ap == NULL && uap->envp) {
			uap->argp = NULL;
			if ((ap = fuword((caddr_t)uap->envp)) != NULL)
				uap->envp++, ne++;
		}
		if (ap == NULL)
			break;
		na++;
		if (ap == -1) {
			error = EFAULT;
			break;
		}
		do {
			if (nc >= NCARGS-1) {
				error = E2BIG;
				break;
			}
			if (sharg) {
				error = copystr(sharg, cp, (unsigned)cc, &len);
				sharg += len;
			} else {
				error = copyinstr((caddr_t)ap, cp, (unsigned)cc,
				    &len);
				ap += len;
			}
			cp += len;
			nc += len;
			cc -= len;
		} while (error == ENOENT);
		if (error) {
			goto badarg;
		}
	}
	nc = (nc + NBPW-1) & ~(NBPW-1);

	/* plan 291: fat binaries and the new load_machfile (0x105251-0x10533e) */
	if (is_fat) {
		lret = fatfile_getarch(vp, (vm_offset_t)fat_header, &fat_arch);
		if (lret != LOAD_SUCCESS) {
			error = load_return_to_errno(lret);
			goto bad;
		}
		error = vn_rdwr(UIO_READ, vp, (caddr_t)&exdata,
		    sizeof (struct mach_header), fat_arch.offset,
		    UIO_SYSSPACE, IO_UNIT, &resid);
		if (error)
			goto bad;
		if (resid) {
			error = EBADEXEC;
			goto bad;
		}
		if (mach_header->magic != MH_MAGIC) {
			error = ENOEXEC;
			goto bad;
		}
		lret = load_machfile(vp, mach_header, fat_arch.offset,
		    fat_arch.size, &load_result);
	} else {
		lret = load_machfile(vp, mach_header, 0,
		    vp->vm_info->vnode_size, &load_result);
	}
	if (lret != LOAD_SUCCESS) {
		error = load_return_to_errno(lret);
		goto bad;
	}
	/*
	 * set SUID/SGID protections, if no tracing
	 */
	if ((utask->uu_procp->p_flag&STRC)==0) {
		/* plan 291: credentials under the lock, POSIX saved ids (0x105356-0x1053f9) */
		px = get_posix_proc(utask->uu_procp->p_pid);
		u_cred_lock();
		if (uid != utask->uu_uid || gid != utask->uu_gid)
			utask->uu_cred = crcopy(utask->uu_cred);
		utask->uu_uid = uid;
		utask->uu_procp->p_uid = uid;
		utask->uu_gid = gid;
		u_cred_unlock();
		px->p_svgid = gid;
		px->p_ruid = utask->uu_ruid;
		px->p_svuid = uid;
	} else
		exception_from_kernel(EXC_BREAKPOINT, 0, 0);	/* plan 291 */

	/*
	 *	Temp hack until ld changes... allocate page 0 if its not
	 *	already allocated.
	 */
	{
		vm_offset_t	addr = 0;
		kern_return_t	ret;

		ret = vm_allocate(current_task()->map, &addr, PAGE_SIZE,
				  FALSE);
		if (ret == KERN_SUCCESS) {
			(void)vm_protect(current_task()->map, 0, PAGE_SIZE,
				FALSE, VM_PROT_NONE);
		}
	}
	if (error) {
badarg:
	/*
	 *	NOTE: to prevent a race condition, getxfile had
	 *	to temporarily unlock the inode.  If new code needs to
	 *	be inserted here before the iput below, and it needs
	 *	to deal with the inode, keep this in mind.
	 */
		goto bad;
	}
	VN_RELE(vp);
	vp = NULL;

	/* plan 291: the Unix stack is made here (0x10548b-0x1054c3) */
	if (load_result.unixproc &&
	    create_unix_stack(current_task()->map, load_result.user_stack)
							!= KERN_SUCCESS) {
		error = load_return_to_errno(LOAD_NOSPACE);
		goto bad;
	}

	/*
	 * Copy back arglist if necessary.
	 */
	ucp = utask->uu_procp->user_stack;	/* plan 210/291 */
#if	sparc	/* plan 888 (SPARC): the SPARC original rounds the argument area with SA(), puts SP a window save area below it and writes the dyld word inside the unixproc group */
	if (load_result.unixproc) {
		if (load_result.dynlinker) {
			ap = ucp - SA(nc + na*NBPW + 5*NBPW);
			(void) suword((caddr_t)ap, load_result.mach_header);
			u.u_ar0[SP] = ap - WINDOWSIZE;
			ap += NBPW;
		} else {
			ap = ucp - SA(nc + na*NBPW + 4*NBPW);
			u.u_ar0[SP] = ap - WINDOWSIZE;
		}
		ucp = ap + na*NBPW + 3*NBPW;
		(void) suword((caddr_t)ap, na-ne);
#else	/* plan 888 (SPARC) */
	if (load_result.unixproc) {
		ucp = ucp - nc - NBPW;
		ap = ucp - na*NBPW - 3*NBPW;
		u.u_ar0[SP] = ap;
		(void) suword((caddr_t)ap, na-ne);
#endif	/* plan 888 (SPARC) */
		nc = 0;
		cc = 0;
		cp = (char *) exec_args;
		cc = NCARGS;
		for (;;) {
			ap += NBPW;
			if (na == ne) {
				(void) suword((caddr_t)ap, 0);
				ap += NBPW;
			}
			if (--na < 0)
				break;
			(void) suword((caddr_t)ap, ucp);
			do {
				error = copyoutstr(cp, (caddr_t)ucp,
						   (unsigned)cc, &len);
				ucp += len;
				cp += len;
				nc += len;
				cc -= len;
			} while (error == ENOENT);
			if (error == EFAULT)
	/*			panic("exec: EFAULT");*/
				break;	/* bad stack - user's problem */
		}
		(void) suword((caddr_t)ap, 0);
	}
#if	sparc	/* plan 888 (SPARC): the SPARC original sets PC and nPC; the dyld word is written above */
	u.u_ar0[PC] = load_result.entry_point;
	u.u_ar0[nPC] = load_result.entry_point + 4;
#else	/* plan 888 (SPARC) */
	if (load_result.dynlinker) {		/* plan 291 (0x1055e3-0x105609) */
		int	sp;

		sp = u.u_ar0[SP] - NBPW;
		u.u_ar0[SP] = sp;
		(void) suword((caddr_t)sp, load_result.mach_header);
	}
	u.u_ar0[PC] = load_result.entry_point;	/* plan 291 */
#endif	/* plan 888 (SPARC) */

	/*
	 * Reset caught signals.  Held signals
	 * remain held through p_sigmask.
	 */
	while (utask->uu_procp->p_sigcatch) {
		nc = ffs((long)utask->uu_procp->p_sigcatch);
		utask->uu_procp->p_sigcatch &= ~sigmask(nc);
		utask->uu_signal[nc] = SIG_DFL;
	}
	/*
	 * Reset stack state to the user stack.
	 * Clear set of signals caught on the signal stack.
	 */
	utask->uu_onstack = 0;
	utask->uu_sigsp = 0;
	utask->uu_sigonstack = 0;
	utask->uu_sigintr = 0;		/* plan 291 (0x105681) */

	for (nc = utask->uu_lastfile; nc >= 0; --nc) {
		if (utask->uu_pofile[nc] & UF_EXCLOSE) {
#if	SUN_LOCK
			register struct file *f;

			f = utask->uu_ofile[nc];
			/* Release all System-V style record locks, if any */
			(void) vno_lockrelease(f);
			closef(f);
#else	SUN_LOCK
			closef(utask->uu_ofile[nc]);
#endif	SUN_LOCK
			utask->uu_ofile[nc] = NULL;
			utask->uu_pofile[nc] = 0;
		}
		utask->uu_pofile[nc] &= ~UF_MAPPED;
	}
	while (utask->uu_lastfile >= 0 && utask->uu_ofile[utask->uu_lastfile] == NULL)
		utask->uu_lastfile--;

	u.u_eosys = JUSTRETURN;	/* XXX */

	/*
	 * Remember file name for accounting.
	 */
	utask->uu_acflag &= ~AFORK;
	if (pn.pn_pathlen > MAXCOMLEN)
		pn.pn_pathlen = MAXCOMLEN;
	bcopy((caddr_t)pn.pn_buf, (caddr_t)utask->uu_comm,
	      (unsigned)(pn.pn_pathlen + 1));
	utask->uu_procp->p_flag |= SEXEC;	/* plan 291 (0x105785) */
bad:
	pn_free(&pn);
	if (exec_args != 0)
		kmem_free_wakeup(kernel_pageable_map, exec_args, NCARGS);
	if (vp)
		VN_RELE(vp);
	u.u_error = error;	/* XXX */
	return(error);
}

#define	unix_stack_size	(u.u_rlimit[RLIMIT_STACK].rlim_cur)

kern_return_t create_unix_stack(map, user_stack)	/* plan 210/291: user_stack argument */
	vm_map_t	map;
	vm_offset_t	user_stack;
{
	vm_size_t	size;
	vm_offset_t	addr;

	u.u_procp->user_stack = user_stack;	/* plan 210/291 (original 0x1057f0) */
	size = round_page(unix_stack_size);
	addr = trunc_page((vm_offset_t)user_stack - size);	/* plan 210/291 */
/*	(void) vm_map_remove(map, addr, addr + size);*/
	return(vm_map_find(map, VM_OBJECT_NULL, (vm_offset_t) 0,
			&addr, size, FALSE));
}

#import <sys/reboot.h>

char		init_program_name[128] =
			"/etc/mach_init\0";

char		init_args[128] = "-xx\0";
struct execa	init_exec_args;
int		init_attempts = 0;

void load_init_program()
{
	vm_offset_t	init_addr;
	int		*old_ap;
	char		*argv[3];
	int		error;

	unix_master();

	error = 0;

	/* init_args are copied in string form directly from bootstrap */
	
	do {
		if (boothowto & RB_INITNAME) {
			printf("init program? ");
			gets(init_program_name, init_program_name);
		}

		if (error && ((boothowto & RB_INITNAME) == 0) &&
					(init_attempts == 1)) {
			static char other_init[] = "/etc/init";
			printf("Load of %s, errno %d, trying %s\n",
				init_program_name, error, other_init);
			error = 0;
			bcopy(other_init, init_program_name,
							sizeof(other_init));
		}

		init_attempts++;

		if (error) {
			printf("Load of %s failed, errno %d\n",
					init_program_name, error);
			error = 0;
			boothowto |= RB_INITNAME;
			continue;
		}

		/*
		 *	Copy out program name.
		 */

		init_addr = VM_MIN_ADDRESS;
		(void) vm_allocate(current_task()->map, &init_addr,
				PAGE_SIZE, TRUE);
		if (init_addr == 0)
			init_addr++;
		(void) copyout((caddr_t) init_program_name,
				(caddr_t) (init_addr),
				(unsigned) sizeof(init_program_name)+1);

		argv[0] = (char *) init_addr;
		init_addr += sizeof(init_program_name);		/* plan 291 */
		init_addr = (vm_offset_t)ROUND_PTR(char, init_addr);	/* plan 291 */

		/*
		 *	Put out first (and only) argument, similarly.
		 *	Assumes everything fits in a page as allocated
		 *	above.
		 */

		(void) copyout((caddr_t) init_args,
				(caddr_t) (init_addr),
				(unsigned) sizeof(init_args));

		argv[1] = (char *) init_addr;
		init_addr += sizeof(init_args);			/* plan 291 */
		init_addr = (vm_offset_t)ROUND_PTR(char, init_addr);	/* plan 291 */

		/*
		 *	Null-end the argument list
		 */

		argv[2] = (char *) 0;
		
		/*
		 *	Copy out the argument list.
		 */
		
		(void) copyout((caddr_t) argv,
				(caddr_t) (init_addr),
				(unsigned) sizeof(argv));

		/*
		 *	Set up argument block for fake call to execve.
		 */

		init_exec_args.fname = argv[0];
		init_exec_args.argp = (char **) init_addr;
		init_exec_args.envp = 0;

		old_ap = u.u_ap;
		u.u_ap = (int *) &init_exec_args;
		error = execve();
		u.u_ap = old_ap;
	} while (error);

	unix_release();
}

check_exec_access(vp)
	struct vnode	*vp;
{
	struct vattr	vattr;
	int		error;
	struct ucred	*cred;

	cred = u.u_cred;
	if (error = VOP_GETATTR(vp, &vattr, cred))
		return(error);

	/*
	 * XXX should change VOP_ACCESS to not let super user always have it
	 * for exec permission on regular files.
	 */
	if (error = VOP_ACCESS(vp, VEXEC, cred))
		return(error);
	if ((u.u_procp->p_flag & STRC)
	    && (error = VOP_ACCESS(vp, VREAD, cred)))
		return(error);
	if (vp->v_type != VREG ||
	   (vattr.va_mode & (VEXEC|(VEXEC>>3)|(VEXEC>>6))) == 0) {
		return(EACCES);
	}
	return(0);
}

/*
 * plan 291 (authored, D024; original static function 0x105a3c): map a
 * load_machfile result to an errno (Darwin 0.1 has the same function).
 */
static int
load_return_to_errno(lrtn)
	load_return_t	lrtn;
{
	switch (lrtn) {
	case LOAD_SUCCESS:
		return 0;
	case LOAD_BADARCH:
		return EBADARCH;
	case LOAD_BADMACHO:
		return EBADMACHO;
	case LOAD_SHLIB:
		return ESHLIBVERS;
	case LOAD_NOSPACE:
		return ENOMEM;
	case LOAD_PROTECT:
		return EACCES;
	case LOAD_RESOURCE:
	case LOAD_FAILURE:
	default:
		return EBADEXEC;
	}
}
