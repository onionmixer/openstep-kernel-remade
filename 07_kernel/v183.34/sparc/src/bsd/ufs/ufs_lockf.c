/*
 * Copyright (c) 1982, 1986, 1989 Regents of the University of California.
 * All rights reserved.
 *
 * This code is derived from software contributed to Berkeley by
 * Scooter Morris at Genentech Inc.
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
 *	@(#)ufs_lockf.c	7.7 (Berkeley) 7/2/91
 */

/*
 * plan 372 (D052, D024): the OPENSTEP 4.2 ufs_lockf.c.  The functions
 * lf_setlock, lf_clearlock, lf_getlock, lf_getblock, lf_findoverlap,
 * lf_addblock, lf_split and lf_wakelock follow the 4.3BSD-Net/2
 * ufs_lockf.c above (lines that differ for the NeXT lock structures of the
 * 4.2 SDK <ufs/lockf.h> are marked plan 372); lf_lockctl, lf_get_svnode,
 * lf_free_svnode, lf_rmblock and lf_free are written from the original
 * bytes (0x142008-0x142883; D024).  lf_wakelock returns int, as the Net/2
 * K&R definition does, and the Net/2 "lock = overlap" assignments in
 * lf_setlock are kept: with these two the diagnostic build reproduces the
 * original register use (plan 367.1, 372); the bytes do not prove that
 * each is what the original source had.
 */

#import <sys/param.h>
#import <sys/systm.h>
#import <sys/user.h>
#import <sys/proc.h>
#import <sys/vnode.h>
#import <sys/file.h>
#import <sys/fcntl.h>
#import <sys/errno.h>
#import <ufs/lockf.h>
#import <kern/kalloc.h>

#define NOLOCKF (struct lockf *)0
#define SELF	0x1
#define OTHERS	0x2

struct lf_svnode *lf_svnode_hash[LF_SVNODE_HSZ];

static struct lf_svnode *lf_get_svnode();	/* plan 372 */
static void lf_free_svnode();	/* plan 372 */
static int lf_setlock();	/* plan 372 */
static int lf_clearlock();	/* plan 372 */
static int lf_getlock();	/* plan 372 */
static struct lockf *lf_getblock();	/* plan 372 */
static int lf_findoverlap();	/* plan 372 */
static void lf_addblock();	/* plan 372 */
static int lf_rmblock();	/* plan 372 */
static void lf_split();	/* plan 372 */
static int lf_wakelock();	/* plan 372 */
static void lf_free();	/* plan 372 */

/*
 * Advisory record locking on a vnode (called from the file system
 * lockctl operations).
 */
int
lf_lockctl(vp, fl, cmd)
	struct vnode *vp;
	register struct flock *fl;
	int cmd;
{
	register struct lockf *lock;
	register struct lf_svnode *svp;
	int error;

	svp = lf_get_svnode(vp);
	lock = (struct lockf *)kalloc(sizeof (struct lockf));
	lock->lf_type = fl->l_type;
	lock->lf_start = fl->l_start;
	lock->lf_end = fl->l_len ? fl->l_start + fl->l_len - 1 : -1;
	lock->lf_posix_procp = get_posix_proc(u.u_procp->p_pid);
	lock->lf_svnodep = svp;
	svp->lf_refcnt++;
	lock->lf_next = NOLOCKF;
	lock->lf_block = NOLOCKF;

	if (cmd == F_GETLK) {
		error = lf_getlock(lock, fl);
		lf_free(lock);
	} else if (fl->l_type == F_UNLCK) {
		error = lf_clearlock(lock);
		lf_free(lock);
	} else {
		if (cmd == F_SETLK)
			lock->lf_flags = LF_NOWAIT;
		else
			lock->lf_flags = LF_WAIT;
		return (lf_setlock(lock));
	}
	lf_free_svnode(svp);
	return (error);
}

/*
 * Find (or make) the shadow vnode of vp and move it to the front of
 * its hash chain.
 */
static struct lf_svnode *
lf_get_svnode(vp)
	register struct vnode *vp;
{
#if	sparc	/* plan 899 (SPARC): the SPARC original compares vp first, links the moved shadow vnode in place and takes the new one in its own variable */
	register struct lf_svnode **hp, **svpp, *svp, *nsvp;

	hp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];
	for (svpp = hp; *svpp; svpp = &svp->lf_next) {
		svp = *svpp;
		if (vp == svp->lf_vnodep) {
			if (svpp == hp)
				goto out;
			*svpp = svp->lf_next;	/* move it to the front */
			svp->lf_next = *hp;
			*hp = svp;
			goto out;
		}
	}
	nsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));
	nsvp->lf_vnodep = vp;
	nsvp->lf_lockfp = NOLOCKF;
	nsvp->lf_refcnt = 0;
	vp->v_count++;
	nsvp->lf_next = *hp;
	*hp = nsvp;
out:
	return (*hp);
#else	/* plan 899 (SPARC) */
	register struct lf_svnode **hp, **svpp, *svp;

	hp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];
	for (svpp = hp; *svpp; svpp = &svp->lf_next) {
		svp = *svpp;
		if (svp->lf_vnodep == vp) {
			if (svpp == hp)
				goto out;
			*svpp = svp->lf_next;	/* move it to the front */
			goto link;
		}
	}
	svp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));
	svp->lf_vnodep = vp;
	svp->lf_lockfp = NOLOCKF;
	svp->lf_refcnt = 0;
	vp->v_count++;
link:
	svp->lf_next = *hp;
	*hp = svp;
out:
	return (*hp);
#endif	/* plan 899 (SPARC) */
}

/*
 * Free a shadow vnode that no lock refers to any more.
 */
static void
lf_free_svnode(svp)
	register struct lf_svnode *svp;
{
	register struct lf_svnode **svpp, *p;

	if (svp->lf_refcnt > 0)
		return;
	for (svpp = &lf_svnode_hash[LF_SVNODE_HASH((int)svp->lf_vnodep)];
	    *svpp; svpp = &p->lf_next) {
		p = *svpp;
		if (p == svp) {
			vn_rele(p->lf_vnodep);
			*svpp = p->lf_next;
			kfree((vm_offset_t)p, sizeof (struct lf_svnode));
			return;
		}
	}
	panic("lf_free_svnode: cannot find shadow vnode in hash list");
}

/*
 * Set a byte-range lock.
 */
static int	/* plan 372: static (Net/2 has an external K&R definition) */
lf_setlock(lock)
	register struct lockf *lock;
{
	register struct lockf *block;
	struct lockf **prev, *overlap, *ltmp;
	int ovcase, priority, needtolink, error;

	priority = PLOCK;
	if (lock->lf_type == F_WRLCK)
		priority += 5;	/* plan 372 */
	/*
	 * Scan lock list for this file looking for locks that would block us.
	 */
	while (block = lf_getblock(lock)) {
		register struct posix_proc *pp;	/* plan 372 */
		int i = 0;

		/*
		 * Free the structure and return if nonblocking.
		 */
		if (lock->lf_flags & LF_NOWAIT) {	/* plan 372 */
			lf_free(lock);	/* plan 372 */
			return (EAGAIN);
		}
		/*
		 * Deadlock detection: follow the chain of processes sleeping (plan 372)
		 * on locks, at most LF_MAXDEPTH deep. (plan 372)
		 */
		pp = block->lf_posix_procp;	/* plan 372 */
		while (pp->p_lockf_chan && i++ < LF_MAXDEPTH) {	/* plan 372 */
			pp = pp->p_lockf_chan->lf_next->lf_posix_procp;	/* plan 372 */
			if (pp == lock->lf_posix_procp) {	/* plan 372 */
				lf_free(lock);	/* plan 372 */
				return (EDEADLK);
			}
		}
		/*
		 * Add our lock to the blocked list and sleep until we're free.
		 */
		lock->lf_next = block;
		lf_addblock(block, lock);
		lock->lf_posix_procp->p_lockf_chan = lock;	/* plan 372 */
		error = sleep((caddr_t)lock, priority | PCATCH);	/* plan 372 */
		lock->lf_posix_procp->p_lockf_chan = NOLOCKF;	/* plan 372 */
		if (error) {	/* plan 372 */
			/* Don't leave a dangling pointer in block list (plan 372) */
			lf_rmblock(block, lock);	/* plan 372 */
			lf_free(lock);	/* plan 372 */
			return (EINTR);	/* plan 372 */
		}
	}
	/*
	 * No blocks!!  Add the lock.  Note that we will
	 * downgrade or upgrade any overlapping locks this
	 * process already owns.
	 *
	 * Skip over locks owned by other processes.
	 * Handle any locks that overlap and are owned by ourselves.
	 */
	prev = &lock->lf_svnodep->lf_lockfp;	/* plan 372 */
	block = lock->lf_svnodep->lf_lockfp;	/* plan 372 */
	needtolink = 1;
	for (;;) {
		if (ovcase = lf_findoverlap(block, lock, SELF, &prev, &overlap))
			block = overlap->lf_next;
		/*
		 * Six cases:
		 *	0) no overlap
		 *	1) overlap == lock
		 *	2) overlap contains lock
		 *	3) lock contains overlap
		 *	4) overlap starts before lock
		 *	5) overlap ends after lock
		 */
		switch (ovcase) {
		case 0: /* no overlap */
			if (needtolink) {
				*prev = lock;
				lock->lf_next = overlap;
			}
			break;

		case 1: /* overlap == lock */
			/*
			 * If downgrading lock, others may be
			 * able to acquire it.
			 */
			if (lock->lf_type == F_RDLCK &&
			    overlap->lf_type == F_WRLCK)
				lf_wakelock(overlap);
			overlap->lf_type = lock->lf_type;
			lf_free(lock);	/* plan 372 */
			lock = overlap; /* for debug output below */
			break;

		case 2: /* overlap contains lock */
			/*
			 * Check for common starting point and different types.
			 */
			if (overlap->lf_type == lock->lf_type) {
				lf_free(lock);	/* plan 372 */
				lock = overlap; /* for debug output below */
				break;
			}
			if (overlap->lf_start == lock->lf_start) {
				*prev = lock;
				lock->lf_next = overlap;
				overlap->lf_start = lock->lf_end + 1;
			} else
				lf_split(overlap, lock);
			lf_wakelock(overlap);
			break;

		case 3: /* lock contains overlap */
			/*
			 * If downgrading lock, others may be able to
			 * acquire it, otherwise take the list.
			 */
			if (lock->lf_type == F_RDLCK &&
			    overlap->lf_type == F_WRLCK) {
				lf_wakelock(overlap);
			} else {
				ltmp = lock->lf_block;
				lock->lf_block = overlap->lf_block;
				lf_addblock(lock, ltmp);
			}
			/*
			 * Add the new lock if necessary and delete the overlap.
			 */
			if (needtolink) {
				*prev = lock;
				lock->lf_next = overlap->lf_next;
				prev = &lock->lf_next;
				needtolink = 0;
			} else
				*prev = overlap->lf_next;
			lf_free(overlap);	/* plan 372 */
			continue;

		case 4: /* overlap starts before lock */
			/*
			 * Add lock after overlap on the list.
			 */
			lock->lf_next = overlap->lf_next;
			overlap->lf_next = lock;
			overlap->lf_end = lock->lf_start - 1;
			prev = &lock->lf_next;
			lf_wakelock(overlap);
			needtolink = 0;
			continue;

		case 5: /* overlap ends after lock */
			/*
			 * Add the new lock before overlap.
			 */
			if (needtolink) {
				*prev = lock;
				lock->lf_next = overlap;
			}
			overlap->lf_start = lock->lf_end + 1;
			lf_wakelock(overlap);
			break;
		}
		break;
	}
	return (0);
}

/*
 * Remove a byte-range lock on a vnode. (plan 372)
 *
 * Generally, find the lock (or an overlap to that lock)
 * and remove it (or shrink it), then wakeup anyone we can.
 */
static int	/* plan 372: static (Net/2 has an external K&R definition) */
lf_clearlock(unlock)
	register struct lockf *unlock;
{
	register struct lockf *lf = unlock->lf_svnodep->lf_lockfp;	/* plan 372 */
	struct lockf *overlap, **prev;
	int ovcase;

	if (lf == NOLOCKF)
		return (0);
	prev = &unlock->lf_svnodep->lf_lockfp;	/* plan 372 */
	while (ovcase = lf_findoverlap(lf, unlock, SELF, &prev, &overlap)) {
		/*
		 * Wakeup the list of locks to be retried.
		 */
		lf_wakelock(overlap);

		switch (ovcase) {

		case 1: /* overlap == lock */
			*prev = overlap->lf_next;
			lf_free(overlap);	/* plan 372 */
			break;

		case 2: /* overlap contains lock: split it */
			if (overlap->lf_start == unlock->lf_start) {
				overlap->lf_start = unlock->lf_end + 1;
				break;
			}
			lf_split(overlap, unlock);
			overlap->lf_next = unlock->lf_next;
			break;

		case 3: /* lock contains overlap */
			*prev = overlap->lf_next;
			lf = overlap->lf_next;
			lf_free(overlap);	/* plan 372 */
			continue;

		case 4: /* overlap starts before lock */
			overlap->lf_end = unlock->lf_start - 1;
			prev = &overlap->lf_next;
			lf = overlap->lf_next;
			continue;

		case 5: /* overlap ends after lock */
			overlap->lf_start = unlock->lf_end + 1;
			break;
		}
		break;
	}
	return (0);
}

/*
 * Check whether there is a blocking lock,
 * and if so return its process identifier.
 */
static int	/* plan 372: static (Net/2 has an external K&R definition) */
lf_getlock(lock, fl)
	register struct lockf *lock;
	register struct flock *fl;
{
	register struct lockf *block;

	if (block = lf_getblock(lock)) {
		fl->l_type = block->lf_type;
		fl->l_whence = L_SET;	/* plan 372 */
		fl->l_start = block->lf_start;
		if (block->lf_end == -1)
			fl->l_len = 0;
		else
			fl->l_len = block->lf_end - block->lf_start + 1;
		fl->l_pid = block->lf_posix_procp->p_pid;	/* plan 372 */
	} else {
		fl->l_type = F_UNLCK;
	}
	return (0);
}

/*
 * Walk the list of locks for a vnode and (plan 372)
 * return the first blocking lock.
 */
static struct lockf *	/* plan 372: static (Net/2 has an external K&R definition) */
lf_getblock(lock)
	register struct lockf *lock;
{
	struct lockf **prev, *overlap, *lf = lock->lf_svnodep->lf_lockfp;	/* plan 372 */

	prev = &lock->lf_svnodep->lf_lockfp;	/* plan 372 */
	while (lf_findoverlap(lf, lock, OTHERS, &prev, &overlap)) {	/* plan 372 */
		/*
		 * We've found an overlap, see if it blocks us
		 */
		if ((lock->lf_type == F_WRLCK || overlap->lf_type == F_WRLCK))
			return (overlap);
		/*
		 * Nope, point to the next one on the list and
		 * see if it blocks us
		 */
		lf = overlap->lf_next;
	}
	return (NOLOCKF);
}

/*
 * Walk the list of locks to (plan 372)
 * find an overlapping lock (if any).
 *
 * NOTE: this returns only the FIRST overlapping lock.  There
 *	 may be more than one.
 */
static int	/* plan 372: static (Net/2 has an external K&R definition) */
lf_findoverlap(lf, lock, type, prev, overlap)
	register struct lockf *lf;
	struct lockf *lock;
	int type;
	struct lockf ***prev;
	struct lockf **overlap;
{
	off_t start, end;

	*overlap = lf;
	if (lf == NOLOCKF)
		return (0);
	start = lock->lf_start;
	end = lock->lf_end;
	while (lf != NOLOCKF) {
		if (((type & SELF) && lf->lf_posix_procp != lock->lf_posix_procp) ||	/* plan 372 */
		    ((type & OTHERS) && lf->lf_posix_procp == lock->lf_posix_procp)) {	/* plan 372 */
			*prev = &lf->lf_next;
			*overlap = lf = lf->lf_next;
			continue;
		}
		/*
		 * OK, check for overlap
		 *
		 * Six cases:
		 *	0) no overlap
		 *	1) overlap == lock
		 *	2) overlap contains lock
		 *	3) lock contains overlap
		 *	4) overlap starts before lock
		 *	5) overlap ends after lock
		 */
		if ((lf->lf_end != -1 && start > lf->lf_end) ||
		    (end != -1 && lf->lf_start > end)) {
			/* Case 0 */
			if ((type & SELF) && end != -1 && lf->lf_start > end)
				return (0);
			*prev = &lf->lf_next;
			*overlap = lf = lf->lf_next;
			continue;
		}
		if ((lf->lf_start == start) && (lf->lf_end == end)) {
			/* Case 1 */
			return (1);
		}
		if ((lf->lf_start <= start) &&
		    (end != -1) &&
		    ((lf->lf_end >= end) || (lf->lf_end == -1))) {
			/* Case 2 */
			return (2);
		}
		if (start <= lf->lf_start &&
		           (end == -1 ||
			   (lf->lf_end != -1 && end >= lf->lf_end))) {
			/* Case 3 */
			return (3);
		}
		if ((lf->lf_start < start) &&
			((lf->lf_end >= start) || (lf->lf_end == -1))) {
			/* Case 4 */
			return (4);
		}
		if ((lf->lf_start > start) &&
			(end != -1) &&
			((lf->lf_end > end) || (lf->lf_end == -1))) {
			/* Case 5 */
			return (5);
		}
		panic("lf_findoverlap: default");
	}
	return (0);
}

/*
 * Add a lock to the end of the blocked list.
 */
static void	/* plan 372: static (Net/2 has an external K&R definition) */
lf_addblock(lock, blocked)
	struct lockf *lock;
	struct lockf *blocked;
{
	register struct lockf *lf;

	if (blocked == NOLOCKF)
		return;
	if ((lf = lock->lf_block) == NOLOCKF) {
		lock->lf_block = blocked;
		return;
	}
	while (lf->lf_block != NOLOCKF)
		lf = lf->lf_block;
	lf->lf_block = blocked;
	return;
}

/*
 * Take a lock off the blocked list it was put on.
 */
static int
lf_rmblock(lf, lock)
	struct lockf *lf;
	struct lockf *lock;
{
	register struct lockf **lfp;

	for (lfp = &lf; *lfp; lfp = &(*lfp)->lf_block) {
		if (*lfp == lock) {
			*lfp = (*lfp)->lf_block;
			return (1);
		}
	}
	return (0);
}

/*
 * Split a lock and a contained region into
 * two or three locks as necessary.
 */
static void	/* plan 372: static (Net/2 has an external K&R definition) */
lf_split(lock1, lock2)
	register struct lockf *lock1;
	register struct lockf *lock2;
{
	register struct lockf *splitlock;

	/*
	 * Check to see if spliting into only two pieces.
	 */
	if (lock1->lf_start == lock2->lf_start) {
		lock1->lf_start = lock2->lf_end + 1;
		lock2->lf_next = lock1;
		return;
	}
	if (lock1->lf_end == lock2->lf_end) {
		lock1->lf_end = lock2->lf_start - 1;
		lock2->lf_next = lock1->lf_next;
		lock1->lf_next = lock2;
		return;
	}
	/*
	 * Make a new lock consisting of the last part of
	 * the encompassing lock
	 */
	splitlock = (struct lockf *)kalloc(sizeof (struct lockf));	/* plan 372 */
	bcopy((caddr_t)lock1, (caddr_t)splitlock, sizeof (struct lockf));	/* plan 372 */
	splitlock->lf_svnodep->lf_refcnt++;	/* plan 372 */
	splitlock->lf_start = lock2->lf_end + 1;
	splitlock->lf_block = NOLOCKF;
	lock1->lf_end = lock2->lf_start - 1;
	/*
	 * OK, now link it in
	 */
	splitlock->lf_next = lock1->lf_next;
	lock2->lf_next = splitlock;
	lock1->lf_next = lock2;
}

/*
 * Wakeup a blocklist
 */
static int	/* plan 372: static (Net/2 has an external K&R definition) */
lf_wakelock(listhead)
	struct lockf *listhead;
{
	register struct lockf *blocklist, *wakelock;

	blocklist = listhead->lf_block;
	listhead->lf_block = NOLOCKF;
	while (blocklist != NOLOCKF) {
		wakelock = blocklist;
		blocklist = blocklist->lf_block;
		wakelock->lf_block = NOLOCKF;
		wakelock->lf_next = NOLOCKF;
		wakeup((caddr_t)wakelock);
	}
}

/*
 * Free a lock and drop its reference on the shadow vnode.
 */
static void
lf_free(lock)
	register struct lockf *lock;
{
	lock->lf_svnodep->lf_refcnt--;
	kfree((vm_offset_t)lock, sizeof (struct lockf));
}
