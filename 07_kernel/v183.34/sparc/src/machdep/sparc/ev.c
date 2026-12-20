/*
 * ev.c -- machine dependent support for the Event Driver (OPENSTEP 4.2
 * SPARC kernel): text [0xf00befbc, 0xf00bf194), __data [0xf0120a48,
 * 0xf0120ae8).
 *
 * Authored for this project (D024; plans 1043 and 1044; D381, D382):
 * written from the original SPARC bytes; the order and the structure of the
 * functions follow the x86 file of this project.  The text is nearly the
 * same as Darwin 0.1 bsd/dev/ev.c.  Main differences: shmem_pfn() and the
 * object made by vm_object_special() in the place of the loop that enters
 * the pages in the task's map, and printf() in the place of IOLog().  Kept
 * as project-authored under D027/D030, without Darwin's notices (license
 * judgement: D017).
 *
 * Kept as the original has it: createEventShmem() does not give back the
 * wired kernel memory when vm_map_find() fails.
 *
 * The file name is that of the x86 file; it and the names of the static
 * function and of the static data are provisional.
 */

#import <sys/types.h>
#import <mach/mach_types.h>
#import <mach/kern_return.h>
#import <kern/kern_port.h>
#import <vm/vm_kern.h>
#import <vm/vm_object.h>
#import <driverkit/return.h>

#ifndef	NULL
#define NULL ((void *)0)
#endif

/*
 * NULL terminated list of event source classes attached to the Event
 * Driver when the Window Server starts up.
 */
static const char *defaultEventSrc[] =
{
	"EventSrcPCPointer",
	"EventSrcPCKeyboard",
	NULL
};

const char **
defaultEventSources()
{
	return defaultEventSrc;
}

/*
 * The page number of a page of the shared memory, for vm_object_special().
 */
static int
shmem_pfn(dev, offset, prot)
	dev_t		dev;
	vm_offset_t	offset;
	int		prot;
{
	return (pmap_extract(kernel_pmap, offset) >> PAGE_SHIFT);
}

/*
 * Set up the memory shared between the Window Server and the kernel:
 * wired kernel memory and a region of the same size in the task's map,
 * backed by an object that holds the pages of the kernel memory.
 */
kern_return_t
createEventShmem(task, size, owner, owner_addr, shmem_addr)
	port_t		task;
	vm_size_t	size;
	struct vm_map	**owner;
	vm_offset_t	*owner_addr;
	vm_offset_t	*shmem_addr;
{
	kern_return_t	krtn;
	vm_map_t	task_map;
	kern_port_t	task_port;
	vm_size_t	shmem_size;
	vm_object_t	object;
	extern vm_map_t convert_port_to_map();
	extern vm_object_t vm_object_special();

	*owner = VM_MAP_NULL;
	if ((task_port = (kern_port_t)IOGetKernPort(task)) == KERN_PORT_NULL)
		return KERN_INVALID_ARGUMENT;
	if ((task_map = convert_port_to_map(task_port)) == VM_MAP_NULL) {
		port_release(task_port);
		return KERN_INVALID_ARGUMENT;
	}
	port_release(task_port);

	shmem_size = round_page(size);

	if (kmem_alloc_wired(kernel_map, shmem_addr, shmem_size)) {
		vm_map_deallocate(task_map);
		return KERN_NO_SPACE;
	}
	object = vm_object_special(0, shmem_pfn, 0, *shmem_addr, shmem_size);
	*owner_addr = 0;
	krtn = vm_map_find(task_map, object, 0, owner_addr, shmem_size, TRUE);
	if (krtn) {
		printf("createEventShmem: vm_map_find() returned %d\n", krtn);
		vm_map_deallocate(task_map);
		return KERN_NO_SPACE;
	}
	*owner = task_map;

	return KERN_SUCCESS;
}

/*
 * Unmap the shared memory area and release the wired memory.
 */
kern_return_t
destroyEventShmem(task, owner, size, owner_addr, shmem_addr)
	port_t		task;
	struct vm_map	*owner;
	vm_size_t	size;
	vm_offset_t	owner_addr;
	vm_offset_t	shmem_addr;
{
	vm_offset_t	off;
	kern_return_t	krtn;
	vm_size_t	shmem_size;

	if (owner == VM_MAP_NULL)
		return KERN_INVALID_ARGUMENT;
	shmem_size = round_page(size);

	for (off = 0; off < shmem_size; off += PAGE_SIZE) {
		pmap_remove(owner->pmap, owner_addr + off,
		    owner_addr + off + PAGE_SIZE);
	}
	krtn = vm_map_remove(owner, owner_addr, owner_addr + shmem_size);
	if (krtn) {
		printf("destroyEventShmem: vm_map_remove() returned %d\n",
		    krtn);
	}
	kmem_free(kernel_map, shmem_addr, shmem_size);

	vm_map_deallocate(owner);
	return krtn;
}
