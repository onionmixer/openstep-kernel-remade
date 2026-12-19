/*
 * machdep/sparc/rmap.c -- resource maps: rminit(), rmalloc(), rmfree(),
 * rmget() and rm_avail().
 *
 * Authored for this project (D024, D237; plans 1027 and 1028; D365,
 * D366): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf00a4de4, 0xf00a5308),
 * __data [0xf0119858, 0xf01198d0).
 * The reference files of this project have callers of these functions but
 * no definition.  The file name and the structure, field and variable
 * names are provisional.
 * The division of [0xf00a32fc, 0xf00a5308) into sparc_init.c,
 * srmmu_init.c and rmap.c is the user choice (D366); sparc_init.c joined
 * with srmmu_init.c, or srmmu_init.c joined with rmap.c, gives the same
 * bytes.
 */

#import <sys/types.h>

/* a resource map: the header, then the free pieces, ended by one of size 0 */
struct map {
	int		m_free;			/* 0x0: unused pieces */
	int		m_want;			/* 0x4: someone waits */
};
struct mapent {
	int		m_size;			/* 0x0 */
	u_int		m_addr;			/* 0x4 */
};

/*
 * Resource maps.  Written from the original bytes; the names of the
 * functions and the texts of the messages are those of the original.
 */
void
rminit(mp, size, addr, name, mapsize)
	struct map	*mp;
	int		size;
	u_int		addr;
	char		*name;
	int		mapsize;
{
	struct mapent	*ep = (struct mapent *)mp + mapsize;

	if (mapsize <= 1) {
		printf("rminit: map %x, mapsize %d too small\n", mp, mapsize);
		panic("rminit");
	}
	ep[-1].m_addr = (u_int)name;
	ep[-1].m_size = 0;
	if (mapsize == 2) {
		mp->m_free = 0;
		return;
	}
	mp->m_free = mapsize - 3;
	ep = (struct mapent *)(mp + 1);
	ep->m_size = size;
	ep->m_addr = addr;
	ep[1].m_size = 0;
	if (size == 0)
		mp->m_free++;
}

u_int
rmalloc(mp, size)
	struct map	*mp;
	int		size;
{
	struct mapent	*ep = (struct mapent *)(mp + 1);
	struct mapent	*bp;
	u_int		addr;

	if (size <= 0)
		panic("rmalloc");
	for (bp = ep; bp->m_size; bp++) {
		if (bp->m_size >= size) {
			addr = bp->m_addr;
			bp->m_addr += size;
			if ((bp->m_size -= size) == 0) {
				do {
					bp->m_size = bp[1].m_size;
					bp->m_addr = bp[1].m_addr;
					bp++;
				} while (bp->m_size);
				mp->m_free++;
			}
			return (addr);
		}
	}
	return (0);
}

void
rmfree(mp, size, addr)
	struct map	*mp;
	int		size;
	u_int		addr;
{
	struct mapent	*bp, *ep;
	int		t;
	u_int		a;

	if (addr == 0 || size <= 0)
		goto bad;
again:
	bp = (struct mapent *)(mp + 1);
	ep = bp;
	for (; bp->m_addr <= addr && bp->m_size != 0; bp++)
		;
	if (bp != ep && bp[-1].m_addr + bp[-1].m_size >= addr) {
		if (bp[-1].m_addr + bp[-1].m_size > addr)
			goto bad;
		t = bp[-1].m_size + size;
		bp[-1].m_size = t;
		if (bp->m_size) {
			if (addr + size >= bp->m_addr) {
				if (addr + size > bp->m_addr)
					goto bad;
				bp[-1].m_size = t + bp->m_size;
				while (bp->m_size) {
					bp->m_size = bp[1].m_size;
					bp->m_addr = bp[1].m_addr;
					bp++;
				}
				mp->m_free++;
			}
		}
	} else if (bp->m_size && addr + size >= bp->m_addr) {
		if (addr + size > bp->m_addr)
			goto bad;
		bp->m_addr -= size;
		bp->m_size += size;
	} else {
		if (mp->m_free == 0) {
			for (ep = bp; ep->m_size; ep++)
				;
			bp = ep - 1;
			if (bp->m_size > ep[-2].m_size)
				bp = ep - 2;
			printf("%s: rmap overflow, lost [%d, %d)\n", ep->m_addr, bp->m_addr, bp->m_addr + bp->m_size);
			bp->m_size = bp[1].m_size;
			bp->m_addr = bp[1].m_addr;
			bp[1].m_size = 0;
			mp->m_free++;
			goto again;
		}
		do {
			a = bp->m_addr;
			bp->m_addr = addr;
			addr = a;
			t = bp->m_size;
			bp->m_size = size;
			bp++;
		} while (size = t);
		mp->m_free--;
	}
	if (mp->m_want) {
		mp->m_want = 0;
		wakeup(mp);
	}
	return;
bad:
	panic("bad rmfree");
}

u_int
rmget(mp, size, addr)
	struct map	*mp;
	int		size;
	u_int		addr;
{
	struct mapent	*ep = (struct mapent *)(mp + 1);
	struct mapent	*bp, *p;
	u_int		end;

	if (size <= 0)
		panic("rmget");
	for (bp = ep; bp->m_size; bp++)
		if (bp->m_addr <= addr && bp->m_addr + bp->m_size > addr)
			break;
	if (bp->m_size == 0)
		return (0);
	end = bp->m_addr + bp->m_size;
	if (end < addr + size)
		return (0);
	if (bp->m_addr == addr) {
		if (bp->m_size == size) {
			p = bp;
			do {
				p->m_size = p[1].m_size;
				p->m_addr = p[1].m_addr;
				p++;
			} while (p->m_size);
			mp->m_free++;
		} else {
			bp->m_addr = addr + size;
			bp->m_size -= size;
		}
	} else if (end == addr + size) {
		bp->m_size -= size;
	} else {
		if (mp->m_free == 0)
			return (0);
		for (p = bp; p->m_size; p++)
			;
		p[1].m_size = 0;
		for (p--; p != bp; p--) {
			p[1].m_size = p->m_size;
			p[1].m_addr = p->m_addr;
		}
		mp->m_free--;
		bp[1].m_addr = addr + size;
		bp[1].m_size = bp->m_addr + bp->m_size - (addr + size);
		bp->m_size = addr - bp->m_addr;
	}
	return (addr);
}

int
rm_avail(mp)
	struct map	*mp;
{
	struct mapent	*bp = (struct mapent *)(mp + 1);
	int		most = 0;

	for (; bp->m_size; bp++)
		if (most < bp->m_size)
			most = bp->m_size;
	return (most);
}
