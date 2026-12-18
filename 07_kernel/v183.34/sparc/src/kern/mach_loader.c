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

/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */

/*
 *	Copyright (C) 1988, 1989,  NeXT, Inc.
 *
 *	File:	kern/mach_loader.c
 *	Author:	Avadis Tevanian, Jr.
 *
 *	Mach object file loader (kernel version, for now).
 *
 * 21-Jul-88  Avadis Tevanian, Jr. (avie) at NeXT
 *	Started.
 */

/*
 * kern/mach_loader.c -- load a Mach-O file into a new task map
 * (plan 262; notices and this comment plan 1020, D358).
 *
 * This file follows Darwin 0.1 kernel/kern/mach_loader.c (the notices
 * above are from that file), a later form of it: load_machfile,
 * parse_machfile, load_segment, load_unixthread, load_thread,
 * load_threadstate, load_threadstack, load_threadentry, load_fvmlib,
 * load_idfvmlib and load_dylinker have its text, local names included
 * (plan 1019); get_macho_vnode follows it in part.  The result was
 * checked against the OPENSTEP 4.2 x86 kernel object
 * [0x15ca74, 0x15d6b8) (D024).  NeXTMach mk-108.1 kern/mach_loader.c is
 * an older form (different arguments, no fat files, no dynamic linker).
 * Differences from Darwin 0.1, from the original bytes: get_macho_vnode
 * uses the 4.3BSD vnode interface (lookupname, check_exec_access,
 * vn_rdwr) and reads only the mach header, vnodes are released with
 * vn_rele, and a segment records the mach header whenever its file
 * offset is 0.
 */

#import <sys/param.h>
#import <sys/types.h>
#import <sys/vnode.h>
#import <sys/uio.h>

#import <mach/mach_types.h>
#import <kern/mfs.h>
#import <kern/thread.h>
#import <kern/task.h>
#import <mach/machine.h>
#import <mach-o/fat.h>
#import <mach-o/loader.h>
#import <architecture/byte_order.h>
#import <vm/vm_kern.h>
#import <vm/vm_map.h>
#import <vm/vm_pager.h>
#import <vm/vnode_pager.h>

/* results (values as in Darwin 0.1 kern/mach_loader.h) */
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
#define LOAD_BADARCH		1	/* CPU type/subtype not found */
#define LOAD_BADMACHO		2	/* malformed mach-o file */
#define LOAD_SHLIB		3	/* shlib version mismatch */
#define LOAD_FAILURE		4	/* Miscellaneous error */
#define LOAD_NOSPACE		5	/* No VM available */
#define LOAD_PROTECT		6	/* protection violation */
#define LOAD_RESOURCE		7	/* resource allocation failure */

extern kern_return_t	vm_allocate_with_pager();
extern pmap_t		pmap_create();
extern load_return_t	fatfile_getarch();

static load_return_t
	parse_machfile(), load_segment(), load_unixthread(), load_thread(),
	load_threadstate(), load_threadstack(), load_threadentry(),
	load_fvmlib(), load_idfvmlib(), load_dylinker(), get_macho_vnode();

load_return_t
load_machfile(
	struct vnode		*vp,
	struct mach_header	*header,
	unsigned long		file_offset,
	unsigned long		macho_size,
	load_result_t		*result
)
{
	pmap_t			pmap;
	vm_map_t		map;
	vm_map_t		old_map;
	load_result_t		myresult;
	load_return_t		lret;

	old_map = current_task()->map;
	pmap = old_map->pmap;
	pmap_reference(pmap);
	map = vm_map_create(pmap,
			old_map->min_offset,
			old_map->max_offset,
			old_map->hdr.entries_pageable);

	if (!result)
		result = &myresult;

	*result = (load_result_t) { 0 };

	lret = parse_machfile(vp, map, header, file_offset, macho_size,
			     0, (unsigned long *)0, result);

	if (lret != LOAD_SUCCESS) {
		vm_map_deallocate(map);	/* the pmap reference goes with it */
		return(lret);
	}

	/* the new map replaces the task's */
	current_task()->map = map;
	vm_map_deallocate(old_map);
	return(LOAD_SUCCESS);
}

/*
 * Map the load commands and act on them in two passes: segments and
 * libraries first, then threads; then the dynamic linker.
 */
static
load_return_t
parse_machfile(
	struct vnode		*vp,
	vm_map_t		map,
	struct mach_header	*header,
	unsigned long		file_offset,
	unsigned long		macho_size,
	int			depth,
	unsigned long		*lib_version,
	load_result_t		*result
)
{
	struct machine_slot	*ms;
	int			ncmds;
	struct load_command	*lcp;
	struct dylinker_command	*dlp = 0;
	vm_pager_t		pager;
	load_return_t		ret;
	vm_offset_t		addr;
	vm_size_t		size;
	int			offset;
	int			pass;

	/* limit library nesting */
	if (depth > 6)
		return(LOAD_FAILURE);
	depth++;

	ms = &machine_slot[0];
	if ((header->cputype != ms->cpu_type) ||
	    !check_cpu_subtype(header->cpusubtype))
		return(LOAD_BADARCH);

	switch (header->filetype) {

	case MH_OBJECT:
	case MH_EXECUTE:
	case MH_PRELOAD:
		if (depth != 1)
			return (LOAD_FAILURE);
		break;

	case MH_FVMLIB:
	case MH_DYLIB:
		if (depth == 1)
			return (LOAD_FAILURE);
		break;

	case MH_DYLINKER:
		if (depth != 2)
			return (LOAD_FAILURE);
		break;

	default:
		return (LOAD_FAILURE);
	}

	pager = (vm_pager_t) vnode_pager_setup(vp, FALSE, TRUE);

	if ((sizeof (struct mach_header) + header->sizeofcmds) > macho_size)
		return(LOAD_BADMACHO);

	size = round_page(sizeof (struct mach_header) + header->sizeofcmds);
	if (size <= 0)
		return(LOAD_BADMACHO);

	addr = 0;
	ret = vm_allocate_with_pager(kernel_map, &addr, size, TRUE, pager,
				     file_offset);
	if (ret != KERN_SUCCESS)
		return(LOAD_NOSPACE);

	for (pass = 1; pass <= 2; pass++) {
		offset = sizeof(struct mach_header);
		ncmds = header->ncmds;
		while (ncmds--) {
			lcp = (struct load_command *)(addr + offset);
			offset += lcp->cmdsize;

			/* the command must lie within sizeofcmds */
			if (offset > header->sizeofcmds
					+ sizeof(struct mach_header)) {
				vm_map_remove(kernel_map, addr, addr + size);
				return(LOAD_BADMACHO);
			}

			switch(lcp->cmd) {
			case LC_SEGMENT:
				if (pass != 1)
					break;
				ret = load_segment(
					       (struct segment_command *) lcp,
						   pager, file_offset,
						   macho_size,
						   vp->vm_info->vnode_size,
						   map,
						   result);
				break;
			case LC_THREAD:
				if (pass != 2)
					break;
				ret = load_thread((struct thread_command *)lcp,
						  result);
				break;
			case LC_UNIXTHREAD:
				if (pass != 2)
					break;
				ret = load_unixthread(
						 (struct thread_command *) lcp,
						 result);
				break;
			case LC_LOADFVMLIB:
				if (pass != 1)
					break;
				ret = load_fvmlib((struct fvmlib_command *)lcp,
						  map, depth);
				break;
			case LC_IDFVMLIB:
				if (pass != 1)
					break;
				if (lib_version) {
					ret = load_idfvmlib(
						(struct fvmlib_command *)lcp,
						lib_version);
				}
				break;
			case LC_LOAD_DYLINKER:
				if (pass != 2)
					break;
				if (depth == 1 || dlp == 0)
					dlp = (struct dylinker_command *)lcp;
				else
					ret = LOAD_FAILURE;
				break;
			default:
				ret = KERN_SUCCESS;	/* ignore other commands */
			}
			if (ret != LOAD_SUCCESS)
				break;
		}
		if (ret != LOAD_SUCCESS)
			break;
	}
	if (ret == LOAD_SUCCESS && dlp != 0)
		ret = load_dylinker(dlp, map, depth, result);

	vm_map_remove(kernel_map, addr, addr + size);
	if ((ret == LOAD_SUCCESS) && (depth == 1) &&
				(result->thread_count == 0))
		ret = LOAD_FAILURE;
	return(ret);
}

static
load_return_t
load_segment(
	struct segment_command	*scp,
	vm_pager_t		pager,
	unsigned long		pager_offset,
	unsigned long		macho_size,
	unsigned long		end_of_file,
	vm_map_t		map,
	load_result_t		*result
)
{
	int			vmsize, copyoffset, copysize;
	kern_return_t		ret;
	vm_offset_t		dest_addr, src_addr;
	vm_map_t		temp_map;

	/* the segment must lie within the file */
	if (scp->fileoff + scp->filesize > macho_size)
		return (LOAD_BADMACHO);

	vmsize = round_page(scp->vmsize);
	if (vmsize < 0)
		return(LOAD_BADMACHO);
	if (vmsize == 0)
		return(KERN_SUCCESS);

	dest_addr = trunc_page(scp->vmaddr);
	ret = vm_map_find(map, VM_OBJECT_NULL, (vm_offset_t)0,
			  &dest_addr, vmsize, FALSE);
	if (ret != KERN_SUCCESS)
		return(LOAD_NOSPACE);

	copysize = round_page(scp->filesize);
	copyoffset = scp->fileoff + pager_offset;
	if (copysize < 0)
		return(LOAD_BADMACHO);

	if (copysize > 0) {
		/* map the file pages through a temporary map */
		temp_map = vm_map_create(pmap_create(copysize),
				 VM_MIN_ADDRESS, VM_MIN_ADDRESS + copysize,
				 TRUE);
		src_addr = VM_MIN_ADDRESS;
		ret = vm_allocate_with_pager(temp_map, &src_addr, copysize,
					     FALSE, pager, copyoffset);
		if (ret != KERN_SUCCESS) {
			vm_map_deallocate(temp_map);
			return(LOAD_NOSPACE);
		}

		/*
		 * A partial last page that is not the end of the file:
		 * zero its tail in a private copy.
		 */
		if (copysize != scp->filesize
		    && (end_of_file == 0
			|| copyoffset + scp->filesize != end_of_file)) {
			vm_offset_t	tmp_addr;
			int		trunc_addr;

			trunc_addr = trunc_page(scp->filesize);

			tmp_addr = 0;
			ret = vm_map_find(kernel_map, VM_OBJECT_NULL,
					  (vm_offset_t)0, &tmp_addr,
					  PAGE_SIZE, TRUE);
			if (ret != KERN_SUCCESS) {
				vm_map_deallocate(temp_map);
				return(LOAD_NOSPACE);
			}

			ret = vm_map_copy(kernel_map, temp_map,
				tmp_addr, PAGE_SIZE, trunc_addr,
				FALSE, FALSE);
			if (ret != KERN_SUCCESS) {
				vm_deallocate(kernel_map, tmp_addr, PAGE_SIZE);
				vm_map_deallocate(temp_map);
				return(LOAD_FAILURE);
			}

			bzero(tmp_addr + (scp->filesize - trunc_addr),
				copysize - scp->filesize);

			ret = vm_map_copy(map, kernel_map,
				dest_addr + trunc_addr, PAGE_SIZE, tmp_addr,
				FALSE, FALSE);
			vm_deallocate(kernel_map, tmp_addr, PAGE_SIZE);
			if (ret != KERN_SUCCESS) {
				vm_map_deallocate(temp_map);
				return(LOAD_FAILURE);
			}

			copysize = trunc_addr;
		}

		ret = vm_map_copy(map, temp_map, dest_addr, copysize, src_addr,
				FALSE, FALSE);
		vm_map_deallocate(temp_map);
		if (ret != KERN_SUCCESS)
			return(LOAD_FAILURE);
	}

	if (scp->maxprot != VM_PROT_DEFAULT) {
		(void) vm_map_protect(map,
				      dest_addr,
				      dest_addr + vmsize,
				      scp->maxprot,
				      TRUE);
	}
	if (scp->initprot != VM_PROT_DEFAULT) {
		(void) vm_map_protect(map,
				      dest_addr,
				      dest_addr + vmsize,
				      scp->initprot,
				      FALSE);
	}
	if (scp->fileoff == 0)		/* plan 262: no filesize test */
		result->mach_header = dest_addr;
	return(LOAD_SUCCESS);
}

static
load_return_t
load_unixthread(
	struct thread_command	*tcp,
	load_result_t		*result
)
{
	thread_t	thread = current_thread();
	load_return_t	ret;

	if (result->thread_count != 0)
		return (LOAD_FAILURE);

	ret = load_threadstack(thread,
		       (unsigned long *)(((vm_offset_t)tcp) +
				sizeof(struct thread_command)),
		       tcp->cmdsize - sizeof(struct thread_command),
		       &result->user_stack);
	if (ret != LOAD_SUCCESS)
		return(ret);

	ret = load_threadentry(thread,
		       (unsigned long *)(((vm_offset_t)tcp) +
				sizeof(struct thread_command)),
		       tcp->cmdsize - sizeof(struct thread_command),
		       &result->entry_point);
	if (ret != LOAD_SUCCESS)
		return(ret);

	ret = load_threadstate(thread,
		       (unsigned long *)(((vm_offset_t)tcp) +
				sizeof(struct thread_command)),
		       tcp->cmdsize - sizeof(struct thread_command));
	if (ret != LOAD_SUCCESS)
		return (ret);

	result->unixproc = TRUE;
	result->thread_count++;

	return(LOAD_SUCCESS);
}

static
load_return_t
load_thread(
	struct thread_command	*tcp,
	load_result_t		*result
)
{
	thread_t	thread;
	kern_return_t	kret;
	load_return_t	lret;

	if (result->thread_count == 0)
		thread = current_thread();
	else {
		kret = thread_create(current_task(), &thread);
		if (kret != KERN_SUCCESS)
			return(LOAD_RESOURCE);
		thread_deallocate(thread);
	}

	lret = load_threadstate(thread,
		       (unsigned long *)(((vm_offset_t)tcp) +
				sizeof(struct thread_command)),
		       tcp->cmdsize - sizeof(struct thread_command));
	if (lret != LOAD_SUCCESS)
		return (lret);

	if (result->thread_count == 0) {
		lret = load_threadstack(current_thread(),
				(unsigned long *)(((vm_offset_t)tcp) +
					sizeof(struct thread_command)),
				tcp->cmdsize - sizeof(struct thread_command),
				&result->user_stack);
		if (lret != LOAD_SUCCESS)
			return(lret);

		lret = load_threadentry(current_thread(),
				(unsigned long *)(((vm_offset_t)tcp) +
					sizeof(struct thread_command)),
				tcp->cmdsize - sizeof(struct thread_command),
				&result->entry_point);
		if (lret != LOAD_SUCCESS)
			return(lret);
	}
	/* other threads start right away */
	else
		thread_resume(thread);

	result->thread_count++;

	return(LOAD_SUCCESS);
}

static
load_return_t
load_threadstate(
	thread_t	thread,
	unsigned long	*ts,
	unsigned long	total_size
)
{
	kern_return_t	ret;
	unsigned long	size;
	int		flavor;

	while (total_size > 0) {
		flavor = *ts++;
		size = *ts++;
		total_size -= (size+2)*sizeof(unsigned long);
		if (total_size < 0)
			return(LOAD_BADMACHO);
		ret = thread_setstatus(thread, flavor, ts, size);
		if (ret != KERN_SUCCESS)
			return(LOAD_FAILURE);
		ts += size;
	}
	return(LOAD_SUCCESS);
}

static
load_return_t
load_threadstack(
	thread_t	thread,
	unsigned long	*ts,
	unsigned long	total_size,
	vm_offset_t	*user_stack
)
{
	kern_return_t	ret;
	unsigned long	size;
	int		flavor;

	*user_stack = 0;
	while (total_size > 0) {
		flavor = *ts++;
		size = *ts++;
		total_size -= (size+2)*sizeof(unsigned long);
		if (total_size < 0)
			return(LOAD_BADMACHO);
		ret = thread_userstack(thread, flavor, ts, size, user_stack);
		if (ret != KERN_SUCCESS)
			return(LOAD_FAILURE);
		ts += size;
	}
	return(LOAD_SUCCESS);
}

static
load_return_t
load_threadentry(
	thread_t	thread,
	unsigned long	*ts,
	unsigned long	total_size,
	vm_offset_t	*entry_point
)
{
	kern_return_t	ret;
	unsigned long	size;
	int		flavor;

	*entry_point = 0;
	while (total_size > 0) {
		flavor = *ts++;
		size = *ts++;
		total_size -= (size+2)*sizeof(unsigned long);
		if (total_size < 0)
			return(LOAD_BADMACHO);
		ret = thread_entrypoint(thread, flavor, ts, size, entry_point);
		if (ret != KERN_SUCCESS)
			return(LOAD_FAILURE);
		ts += size;
	}
	return(LOAD_SUCCESS);
}

static
load_return_t
load_fvmlib(
	struct fvmlib_command	*lcp,
	vm_map_t		map,
	int			depth
)
{
	char			*name;
	char			*p;
	struct vnode		*vp;
	struct mach_header	header;
	unsigned long		file_offset;
	unsigned long		macho_size;
	unsigned long		lib_version;
	load_result_t		myresult;
	kern_return_t		ret;

	name = (char *)lcp + lcp->fvmlib.name.offset;

	/* the name must end inside the command */
	p = name;
	do {
		if (p >= (char *)lcp + lcp->cmdsize)
			return(LOAD_BADMACHO);
	} while (*p++);

	ret = get_macho_vnode(name, &header, &file_offset, &macho_size, &vp);
	if (ret)
		return (ret);

	myresult = (load_result_t) { 0 };

	ret = parse_machfile(vp, map, &header,
				file_offset, macho_size,
				depth, &lib_version, &myresult);

	if ((ret == LOAD_SUCCESS) &&
	    (lib_version < lcp->fvmlib.minor_version))
		ret = LOAD_SHLIB;

	vn_rele(vp);
	return(ret);
}

static
load_return_t
load_idfvmlib(
	struct fvmlib_command	*lcp,
	unsigned long		*version
)
{
	*version = lcp->fvmlib.minor_version;
	return(LOAD_SUCCESS);
}

static
load_return_t
load_dylinker(
	struct dylinker_command	*lcp,
	vm_map_t		map,
	int			depth,
	load_result_t		*result
)
{
	char			*name;
	char			*p;
	struct vnode		*vp;
	struct mach_header	header;
	unsigned long		file_offset;
	unsigned long		macho_size;
	vm_map_t		copy_map;
	load_result_t		myresult;
	kern_return_t		ret;

	name = (char *)lcp + lcp->name.offset;

	/* the name must end inside the command */
	p = name;
	do {
		if (p >= (char *)lcp + lcp->cmdsize)
			return(LOAD_BADMACHO);
	} while (*p++);

	ret = get_macho_vnode(name, &header, &file_offset, &macho_size, &vp);
	if (ret)
		return (ret);

	copy_map = vm_map_create(pmap_create(macho_size),
			map->min_offset, map->max_offset, TRUE);

	myresult = (load_result_t) { 0 };

	/* load into the scratch map, then copy where there is room */
	ret = parse_machfile(vp, copy_map, &header,
				file_offset, macho_size,
				depth, 0, &myresult);

	if (ret)
		goto out;

	if (copy_map->hdr.nentries > 0) {
		vm_offset_t	dyl_start, map_addr;
		vm_size_t	dyl_length;

		dyl_start = vm_map_first_entry(copy_map)->vme_start;
		dyl_length = vm_map_last_entry(copy_map)->vme_end - dyl_start;

		map_addr = dyl_start;
		if (vm_map_find(map, VM_OBJECT_NULL, 0,
				    &map_addr, dyl_length, FALSE) &&
			vm_map_find(map, VM_OBJECT_NULL, 0,
					&map_addr, dyl_length, TRUE))
			ret = LOAD_NOSPACE;
		else if (vm_map_copy(map, copy_map,
					map_addr, dyl_length, dyl_start,
					FALSE, FALSE))
			ret = LOAD_NOSPACE;

		if (map_addr != dyl_start)
			myresult.entry_point += (map_addr - dyl_start);
	}
	else
		ret = LOAD_FAILURE;

	if (ret == LOAD_SUCCESS) {
		result->dynlinker = TRUE;
		result->entry_point = myresult.entry_point;
	}
out:
	vm_map_deallocate(copy_map);

	vn_rele(vp);
	return (ret);
}

/*
 * Look up path and read its mach header, taking the architecture
 * from a fat file.
 */
static
load_return_t
get_macho_vnode(
	char			*path,
	struct mach_header	*mach_header,
	unsigned long		*file_offset,
	unsigned long		*macho_size,
	struct vnode		**vpp
)
{
	struct vnode		*vp;
	boolean_t		is_fat;
	struct fat_arch		fat_arch;
	int			error;
	union {
		struct mach_header	mach_header;
		struct fat_header	fat_header;
	} header;

#if	sparc	/* plan 904 (SPARC): the SPARC original initializes error (clr %l1) */
	error = LOAD_SUCCESS;
#endif	/* plan 904 (SPARC) */
	if (lookupname(path, UIO_SYSSPACE, FOLLOW_LINK,
	    (struct vnode **)0, &vp))
		return(LOAD_FAILURE);

	if (check_exec_access(vp)) {
		error = LOAD_PROTECT;
		goto bad;
	}

	if (vn_rdwr(UIO_READ, vp, (caddr_t)&header,
	    sizeof(header.mach_header), 0, UIO_SYSSPACE, IO_UNIT, (int *)0)) {
		error = LOAD_FAILURE;
		goto bad;
	}

	if (header.mach_header.magic == MH_MAGIC)
	    is_fat = FALSE;
	else if (header.fat_header.magic == FAT_MAGIC ||
		 header.fat_header.magic == FAT_CIGAM)
	    is_fat = TRUE;
	else {
	    error = LOAD_BADMACHO;
	    goto bad;
	}

	if (is_fat) {
		/* the best architecture's header */
		error = fatfile_getarch(vp, &header.fat_header, &fat_arch);
		if (error != LOAD_SUCCESS)
			goto bad;

		if (vn_rdwr(UIO_READ, vp, (caddr_t)&header,
		    sizeof(header.mach_header), fat_arch.offset,
		    UIO_SYSSPACE, IO_UNIT, (int *)0)) {
			error = LOAD_FAILURE;
			goto bad;
		}

		if (header.mach_header.magic != MH_MAGIC) {
			error = LOAD_BADMACHO;
			goto bad;
		}

#if	sparc	/* plan 904 (SPARC): the SPARC original ends each branch with its own *vpp = vp; return(error) */
		*mach_header = header.mach_header;
		*file_offset = fat_arch.offset;
		*macho_size = fat_arch.size;
		*vpp = vp;
		return(error);
	} else {
		*mach_header = header.mach_header;
		*file_offset = 0;
		*macho_size = vp->vm_info->vnode_size;
		*vpp = vp;
		return(error);
	}
#else	/* plan 904 (SPARC) */
		*mach_header = header.mach_header;
		*file_offset = fat_arch.offset;
		*macho_size = fat_arch.size;
	} else {
		*mach_header = header.mach_header;
		*file_offset = 0;
		*macho_size = vp->vm_info->vnode_size;
	}

	*vpp = vp;
	return(LOAD_SUCCESS);
#endif	/* plan 904 (SPARC) */

bad:
	vn_rele(vp);
	return(error);
}
