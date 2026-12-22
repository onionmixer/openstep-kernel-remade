/* 
 * Mach Operating System
 * Copyright (c) 1987 Carnegie-Mellon University
 * All rights reserved.  The CMU software License Agreement specifies
 * the terms and conditions for use and redistribution.
 *
 * HISTORY
 * 30-Jul-90  John Seamons (jks) at NeXT
 *	Fix inet_ntoa() so it doesn't overwrite the supplied argument!
 */
/*
 * Copyright (c) 1982, 1986 Regents of the University of California.
 * All rights reserved.
 *
 * Redistribution and use in source and binary forms are permitted
 * provided that this notice is preserved and that due credit is given
 * to the University of California at Berkeley. The name of the University
 * may not be used to endorse or promote products derived from this
 * software without specific prior written permission. This software
 * is provided ``as is'' without express or implied warranty.
 *
 *	@(#)in.c	7.7 (Berkeley) 4/3/88
 */

/*
 * The text of these functions follows Darwin 0.1 kernel/bsd/netinet/in.c or
 * parts of it, or is nearer to it than to the reference named elsewhere in
 * this file (measured in plan 1110): in_netof, inet_ntoa, in_addmulti,
 * in_delmulti.  The notices of that file:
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
 * Copyright (c) 1982, 1986, 1991, 1993
 *	The Regents of the University of California.  All rights reserved.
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
 *	@(#)in.c	8.4 (Berkeley) 1/9/95
 */
/* Modified 2026-12-23: see 07_kernel/MODIFICATIONS.md */

#import <sys/param.h>
#import <sys/ioctl.h>
#import <sys/mbuf.h>
#import <sys/protosw.h>
#import <sys/socket.h>
#import <sys/socketvar.h>
#import <sys/uio.h>
#import <sys/dir.h>
#import <sys/user.h>
#import <netinet/in_systm.h>
#import <net/if.h>
#import <net/route.h>
#import <net/af.h>
#if	NeXT
#import <net/netisr.h>
#import <net/netbuf.h>
#endif	NeXT

#import <netinet/in.h>
#import <netinet/in_var.h>
#import <netinet/in_systm.h>
#import <netinet/ip.h>
#import <netinet/ip_icmp.h>	/* plan 171: ICMP_MASKREQ/ICMP_MASKREPLY */

#import <machine/spl.h>

#ifdef INET
inet_hash(sin, hp)
	register struct sockaddr_in *sin;
	struct afhash *hp;
{
	register u_long n;

	n = in_netof(sin->sin_addr);
	if (n)
	    while ((n & 0xff) == 0)
		n >>= 8;
	hp->afh_nethash = n;
	hp->afh_hosthash = ntohl(sin->sin_addr.s_addr);
}

inet_netmatch(sin1, sin2)
	struct sockaddr_in *sin1, *sin2;
{

	return (in_netof(sin1->sin_addr) == in_netof(sin2->sin_addr));
}

/*
 * Formulate an Internet address from network + host.
 */
struct in_addr
in_makeaddr(net, host)
	u_long net, host;
{
	register struct in_ifaddr *ia;
	register u_long mask;
	u_long addr;

	if (IN_CLASSA(net))
		mask = IN_CLASSA_HOST;
	else if (IN_CLASSB(net))
		mask = IN_CLASSB_HOST;
	else
		mask = IN_CLASSC_HOST;
	for (ia = in_ifaddr; ia; ia = ia->ia_next)
		if ((ia->ia_netmask & net) == ia->ia_net) {
			mask = ~ia->ia_subnetmask;
			break;
		}
	addr = htonl(net | (host & mask));
	return (*(struct in_addr *)&addr);
}

/*
 * Return the network number from an internet address.
 */
u_long
in_netof(in)
	struct in_addr in;
{
	register u_long i = ntohl(in.s_addr);
	register u_long net;
	register struct in_ifaddr *ia;

	if (IN_CLASSA(i))
		net = i & IN_CLASSA_NET;
	else if (IN_CLASSB(i))
		net = i & IN_CLASSB_NET;
	else if (IN_CLASSC(i))
		net = i & IN_CLASSC_NET;
#ifdef	MULTICAST
	else if (IN_CLASSD(i))		/* plan 171 (authored) */
		net = i & IN_CLASSD_NET;
#endif	MULTICAST
	else
		return (0);

	/*
	 * Check whether network is a subnet;
	 * if so, return subnet number.
	 */
	for (ia = in_ifaddr; ia; ia = ia->ia_next)
		if (net == ia->ia_net)
			return (i & ia->ia_subnetmask);
	return (net);
}

/*
 * Return the host portion of an internet address.
 */
u_long
in_lnaof(in)
	struct in_addr in;
{
	register u_long i = ntohl(in.s_addr);
	register u_long net, host;
	register struct in_ifaddr *ia;

	if (IN_CLASSA(i)) {
		net = i & IN_CLASSA_NET;
		host = i & IN_CLASSA_HOST;
	} else if (IN_CLASSB(i)) {
		net = i & IN_CLASSB_NET;
		host = i & IN_CLASSB_HOST;
	} else if (IN_CLASSC(i)) {
		net = i & IN_CLASSC_NET;
		host = i & IN_CLASSC_HOST;
#ifdef	MULTICAST
	} else if (IN_CLASSD(i)) {	/* plan 171 (authored) */
		net = i & IN_CLASSD_NET;
		host = i & IN_CLASSD_HOST;
#endif	MULTICAST
	} else
		return (i);

	/*
	 * Check whether network is a subnet;
	 * if so, use the modified interpretation of `host'.
	 */
	for (ia = in_ifaddr; ia; ia = ia->ia_next)
		if (net == ia->ia_net)
			return (host &~ ia->ia_subnetmask);
	return (host);
}

#ifndef SUBNETSARELOCAL
#define	SUBNETSARELOCAL	1
#endif
int subnetsarelocal = SUBNETSARELOCAL;
/*
 * Return 1 if an internet address is for a ``local'' host
 * (one to which we have a connection).  If subnetsarelocal
 * is true, this includes other subnets of the local net.
 * Otherwise, it includes only the directly-connected (sub)nets.
 */
in_localaddr(in)
	struct in_addr in;
{
	register u_long i = ntohl(in.s_addr);
	register struct in_ifaddr *ia;

	if (subnetsarelocal) {
		for (ia = in_ifaddr; ia; ia = ia->ia_next)
			if ((i & ia->ia_netmask) == ia->ia_net)
				return (1);
	} else {
		for (ia = in_ifaddr; ia; ia = ia->ia_next)
			if ((i & ia->ia_subnetmask) == ia->ia_subnet)
				return (1);
	}
	return (0);
}

/*
 * Determine whether an IP address is in a reserved set of addresses
 * that may not be forwarded, or whether datagrams to that destination
 * may be forwarded.
 */
in_canforward(in)
	struct in_addr in;
{
	register u_long i = ntohl(in.s_addr);
	register u_long net;

	if (IN_EXPERIMENTAL(i))
		return (0);
	if (IN_CLASSA(i)) {
		net = i & IN_CLASSA_NET;
		if (net == 0 || net == IN_LOOPBACKNET)
			return (0);
	}
	return (1);
}

int	in_interfaces;		/* number of external internet interfaces */
#if	NeXT
#else	NeXT
extern	struct ifnet loif;
#endif

/*
 * Generic internet control operations (ioctl's).
 * Ifp is 0 if not an interface-specific ioctl.
 */
/* ARGSUSED */
in_control(so, cmd, data, ifp)
	struct socket *so;
	int cmd;
	caddr_t data;
	register struct ifnet *ifp;
{
	register struct ifreq *ifr = (struct ifreq *)data;
	register struct in_ifaddr *ia = 0;
	struct ifaddr *ifa;
	struct mbuf *m;
	int error;
	int i;		/* plan 171 */

	/*
	 * Find address for this interface, if it exists.
	 */
	if (ifp)
		for (ia = in_ifaddr; ia; ia = ia->ia_next)
			if (ia->ia_ifp == ifp)
				break;

	switch (cmd) {

	case SIOCSIFADDR:
	case SIOCSIFNETMASK:
	case SIOCSIFDSTADDR:
#if	NeXT
	case SIOCAUTONETMASK:
#endif	NeXT

		if (!suser())
			return (u.u_error);

		if (ifp == 0)
			panic("in_control");
		if (ia == (struct in_ifaddr *)0) {
			m = m_getclr(M_WAIT, MT_IFADDR);
			if (m == (struct mbuf *)NULL)
				return (ENOBUFS);
			if (ia = in_ifaddr) {
				for ( ; ia->ia_next; ia = ia->ia_next)
					;
				ia->ia_next = mtod(m, struct in_ifaddr *);
			} else
				in_ifaddr = mtod(m, struct in_ifaddr *);
			ia = mtod(m, struct in_ifaddr *);
			if (ifa = ifp->if_addrlist) {
				for ( ; ifa->ifa_next; ifa = ifa->ifa_next)
					;
				ifa->ifa_next = (struct ifaddr *) ia;
			} else
				ifp->if_addrlist = (struct ifaddr *) ia;
			ia->ia_ifp = ifp;
			IA_SIN(ia)->sin_family = AF_INET;
#if	NeXT
			if (!(ifp->if_flags & IFF_LOOPBACK)) 
				in_interfaces++;
#else	NeXT
			if (ifp != &loif)
				in_interfaces++;
#endif	NeXT
		}
		break;

#if	NeXT
	case SIOCAUTOADDR:
		break;
#endif	NeXT
		
	case SIOCSIFBRDADDR:
		if (!suser())
			return (u.u_error);
		/* FALLTHROUGH */

	default:
		if (ia == (struct in_ifaddr *)0)
			return (EADDRNOTAVAIL);
		break;
	}

	switch (cmd) {

	case SIOCGIFADDR:
		ifr->ifr_addr = ia->ia_addr;
		break;

	case SIOCGIFBRDADDR:
		if ((ifp->if_flags & IFF_BROADCAST) == 0)
			return (EINVAL);
		ifr->ifr_dstaddr = ia->ia_broadaddr;
		break;

	case SIOCGIFDSTADDR:
		if ((ifp->if_flags & IFF_POINTOPOINT) == 0)
			return (EINVAL);
		ifr->ifr_dstaddr = ia->ia_dstaddr;
		break;

	case SIOCGIFNETMASK:
#define	satosin(sa)	((struct sockaddr_in *)(sa))
		satosin(&ifr->ifr_addr)->sin_family = AF_INET;
		satosin(&ifr->ifr_addr)->sin_addr.s_addr = htonl(ia->ia_subnetmask);
		break;

	case SIOCSIFDSTADDR:
	    {
		struct sockaddr oldaddr;

		if ((ifp->if_flags & IFF_POINTOPOINT) == 0)
			return (EINVAL);
		oldaddr = ia->ia_dstaddr;
		ia->ia_dstaddr = ifr->ifr_dstaddr;
#if	NeXT
		/*
		 * XXX: cast "struct ifnet *" to netif_t
		 */
		if (ifp->if_control &&
		    (error = if_ioctl((netif_t)ifp, SIOCSIFDSTADDR, 
				      (void *)ia))) {
			ia->ia_dstaddr = oldaddr;
			return (error);
		}
#else	NeXT
		if (ifp->if_ioctl &&
		    (error = (*ifp->if_ioctl)(ifp, SIOCSIFDSTADDR, ia))) {
			ia->ia_dstaddr = oldaddr;
			return (error);
		}
#endif	NeXT
		if (ia->ia_flags & IFA_ROUTE) {
			rtinit(&oldaddr, &ia->ia_addr, (int)SIOCDELRT,
			    RTF_HOST);
			rtinit(&ia->ia_dstaddr, &ia->ia_addr, (int)SIOCADDRT,
			    RTF_HOST|RTF_UP);
		}
	    }
		break;

	case SIOCSIFBRDADDR:
		if ((ifp->if_flags & IFF_BROADCAST) == 0)
			return (EINVAL);
		ia->ia_broadaddr = ifr->ifr_broadaddr;
		break;

	case SIOCSIFADDR:
#if	NeXT
		ifp->if_flags &= ~(IFF_AUTODONE);
#endif	NeXT
		return (in_ifinit(ifp, ia, &ifr->ifr_addr));

	case SIOCSIFNETMASK:
		/* plan 171 (authored; original 0x123a24-0x123a46) */
		ia->ia_flags &= ~(IFA_NETMASK_AUTH | IFA_AWAITING_MASK);
		ia->ia_subnetmask = ntohl(satosin(&ifr->ifr_addr)->sin_addr.s_addr);
		if (ia->ia_subnetmask) {
			ia->ia_flags |= IFA_NETMASK_AUTH;
			icmp_sendMaskPacket(ifp, ICMP_MASKREPLY, 0);
		}
		break;

#if	NeXT
	case SIOCAUTONETMASK:
		/* plan 171 (authored; original 0x123a4c-0x123aa4) */
		ia->ia_flags &= ~IFA_NETMASK_AUTH;
		if ((ifp->if_flags & IFF_UP) == 0) {
			return (ENETDOWN);
		}
		ia->ia_flags |= IFA_AWAITING_MASK;
		for (i = 0; i <= 4; i++) {
			error = icmp_sendMaskPacket(ifp, ICMP_MASKREQ,
			    i > 5 ? 32 : (1 << i) >> 1);
			if (error)
				return (error);
			if ((ia->ia_flags & IFA_AWAITING_MASK) == 0)
				return (0);
		}
		return (ENETDOWN);
#endif	NeXT

	default:
#if	NeXT
		if (ifp == 0 || ifp->if_control == 0)
			return (EOPNOTSUPP);
		/*
		 * XXX: cast "struct ifnet *" to netif_t
		 */
		return (if_ioctl((netif_t)ifp, cmd, (void *)data));
#else	NeXT
		if (ifp == 0 || ifp->if_ioctl == 0)
			return (EOPNOTSUPP);
		return ((*ifp->if_ioctl)(ifp, cmd, data));
#endif	NeXT
	}
	return (0);
}

/*
 * Initialize an interface's internet address
 * and routing table entry.
 */
in_ifinit(ifp, ia, sin)
	register struct ifnet *ifp;
	register struct in_ifaddr *ia;
	struct sockaddr_in *sin;
{
	register u_long i = ntohl(sin->sin_addr.s_addr);
	struct sockaddr oldaddr;
	struct sockaddr_in netaddr;
	int s = splimp(), error;
#ifdef	MULTICAST
	struct in_addr addr;	/* plan 171 */
#endif	MULTICAST

	oldaddr = ia->ia_addr;
	ia->ia_addr = *(struct sockaddr *)sin;

	/*
	 * Give the interface a chance to initialize
	 * if this is its first address,
	 * and to validate the address if necessary.
	 */
#if	NeXT
	/*
	 * XXX: cast "struct ifnet *" to netif_t
	 */
	if (ifp->if_control && (error = if_ioctl((netif_t)ifp, SIOCSIFADDR, 
						 (void *)ia))) {
#else	NeXT
	if (ifp->if_ioctl && (error = (*ifp->if_ioctl)(ifp, SIOCSIFADDR, ia))) {
#endif	NeXT
		splx(s);
		ia->ia_addr = oldaddr;
		return (error);
	}

	/*
	 * Delete any previous route for an old address.
	 */
	bzero((caddr_t)&netaddr, sizeof (netaddr));
	netaddr.sin_family = AF_INET;
	if (ia->ia_flags & IFA_ROUTE) {
		if (ifp->if_flags & IFF_LOOPBACK)
			rtinit(&oldaddr, &oldaddr, (int)SIOCDELRT, RTF_HOST);
		else if (ifp->if_flags & IFF_POINTOPOINT)
			rtinit(&ia->ia_dstaddr, &oldaddr, (int)SIOCDELRT,
			    RTF_HOST);
		else {
			netaddr.sin_addr = in_makeaddr(ia->ia_subnet,
			    INADDR_ANY);
			rtinit((struct sockaddr *)&netaddr, &oldaddr, 
			    (int)SIOCDELRT, 0);
		}
		ia->ia_flags &= ~IFA_ROUTE;
	}
	if (IN_CLASSA(i))
		ia->ia_netmask = IN_CLASSA_NET;
	else if (IN_CLASSB(i))
		ia->ia_netmask = IN_CLASSB_NET;
	else
		ia->ia_netmask = IN_CLASSC_NET;
	ia->ia_net = i & ia->ia_netmask;
	/*
	 * The subnet mask includes at least the standard network part,
	 * but may already have been set to a larger value.
	 */
	ia->ia_subnetmask |= ia->ia_netmask;
	ia->ia_subnet = i & ia->ia_subnetmask;
	if (ifp->if_flags & IFF_BROADCAST) {
		ia->ia_broadaddr.sa_family = AF_INET;
		((struct sockaddr_in *)(&ia->ia_broadaddr))->sin_addr =
			in_makeaddr(ia->ia_subnet, INADDR_BROADCAST);
		ia->ia_netbroadcast.s_addr =
		    htonl(ia->ia_net | (INADDR_BROADCAST &~ ia->ia_netmask));
	}
	/*
	 * Add route for the network.
	 */
	if (ifp->if_flags & IFF_LOOPBACK)
		rtinit(&ia->ia_addr, &ia->ia_addr, (int)SIOCADDRT,
		    RTF_HOST|RTF_UP);
	else if (ifp->if_flags & IFF_POINTOPOINT)
		rtinit(&ia->ia_dstaddr, &ia->ia_addr, (int)SIOCADDRT,
		    RTF_HOST|RTF_UP);
	else {
		netaddr.sin_addr = in_makeaddr(ia->ia_subnet, INADDR_ANY);
		rtinit((struct sockaddr *)&netaddr, &ia->ia_addr,
		    (int)SIOCADDRT, RTF_UP);
	}
	ia->ia_flags |= IFA_ROUTE;
#ifdef	MULTICAST
	/* plan 171 (authored; original 0x123d23-0x123d33): join the all-hosts group */
	addr.s_addr = htonl(INADDR_ALLHOSTS_GROUP);
	in_addmulti(addr, ifp);
#endif	MULTICAST
	splx(s);
	return (0);
}

/*
 * Return address info for specified internet network.
 */
struct in_ifaddr *
in_iaonnetof(net)
	u_long net;
{
	register struct in_ifaddr *ia;

	for (ia = in_ifaddr; ia; ia = ia->ia_next)
		if (ia->ia_subnet == net)
			return (ia);
	return ((struct in_ifaddr *)0);
}

/*
 * Return 1 if the address might be a local broadcast address.
 */
in_broadcast(in)
	struct in_addr in;
{
	register struct in_ifaddr *ia;
	u_long t;

	/*
	 * Look through the list of addresses for a match
	 * with a broadcast address.
	 */
	for (ia = in_ifaddr; ia; ia = ia->ia_next)
	    if (ia->ia_ifp->if_flags & IFF_BROADCAST) {
		if (satosin(&ia->ia_broadaddr)->sin_addr.s_addr == in.s_addr)
		     return (1);
		/*
		 * Check for old-style (host 0) broadcast.
		 */
		if ((t = ntohl(in.s_addr)) == ia->ia_subnet || t == ia->ia_net)
		    return (1);
	}
	if (in.s_addr == INADDR_BROADCAST || in.s_addr == INADDR_ANY)
		return (1);
	return (0);
}

#ifdef NeXT
/*
 * Returns a printable string version of an internet address.
 * Modified from Sun source to take a pointer argument instead of the address
 * itself.
 * @(#)in.c	2.1 88/05/18 4.0NFSSRC SMI;	from UCB 7.1 6/5/86 
 */
char *
inet_ntoa(
	  struct in_addr *inp
	  )
{
	register unsigned char *p;
	register char *b;
	static char buf[20];
	int i;
	struct in_addr ina;
	
	ina = *inp;
	p = (unsigned char *)&ina;
	b = buf;
	for (i=0; i<4; i++) {
		if (i) *b++ = '.';
		if (*p > 99) {
			*b++ = '0' + (*p / 100);
			if ((*p % 100) / 10 == 0)	/* plan 171 (authored; original bytes) */
				*b++ = '0';
			*p %= 100;
		}
		if (*p > 9) {
			*b++ = '0' + (*p / 10);
			*p %= 10;
		}
		*b++ = '0' + *p;
		p++;
	}
	*b++ = 0;
	return(buf);
}

void
inet_queue(
	   struct ifnet *ifp,
	   netbuf_t nb
	   )
{
	struct ifqueue *inq;
	int s;
	struct mbuf *m = (struct mbuf *)nb; /* XXX */
	struct mbuf *ifm;

	schednetisr(NETISR_IP);
	inq = &ipintrq;
	s = splimp();
	if (IF_QFULL(inq)) {
		IF_DROP(inq);
		m_freem(m);
	} else {
		/*
		 * Place interface pointer before the data
		 * for the receiving protocol.
		 */
		if (m->m_off <= MMAXOFF &&
		    m->m_off >= MMINOFF + sizeof(struct ifnet *)) {
			ifm = m;
			ifm->m_off -= sizeof(struct ifnet *);
			ifm->m_len += sizeof(struct ifnet *);
		} else {
			MGET(ifm, M_DONTWAIT, MT_HEADER);
			if (ifm != NULL) {
				ifm->m_off = MMINOFF;
				ifm->m_len = sizeof(struct ifnet *);
				ifm->m_next = m;
			}
		}
		if (ifm != NULL) {
			*(mtod(ifm, struct ifnet **)) = ifp;
			IF_ENQUEUE(inq, ifm);
		} else {
			IF_DROP(inq);
			m_freem(m);
		}
	}
	splx(s);
}


#endif /* NeXT */

#ifdef	MULTICAST
/*
 * plan 171 (authored, D024; original _in_addmulti 0x123fc0 and _in_delmulti
 * 0x1240d4, MULTICAST 1.0 form): add or drop a membership in a multicast group.
 */
struct in_multi *
in_addmulti(addr, ifp)
	struct in_addr addr;
	struct ifnet *ifp;
{
	register struct in_multi *inm;
	struct in_ifaddr *ia;
	struct mbuf *m;
	struct ifreq ifr;
	caddr_t ifrp;	/* plan 171.1 (variant v1) */
	int s = splnet();

	IN_LOOKUP_MULTI(addr, ifp, inm);
	if (inm != NULL) {
		++inm->inm_refcount;
	} else {
		IFP_TO_IA(ifp, ia);
		if (ia == NULL ||
		    (m = m_getclr(M_DONTWAIT, MT_IPMADDR)) == NULL) {
			splx(s);
			return (NULL);
		}
		inm = mtod(m, struct in_multi *);
		inm->inm_addr = addr;
		inm->inm_ifp = ifp;
		inm->inm_refcount = 1;
		inm->inm_ia = ia;	/* plan 171.1: after refcount (original store order) */
		inm->inm_next = ia->ia_multiaddrs;
		ia->ia_multiaddrs = inm;
		ifrp = (caddr_t)&ifr;
		((struct sockaddr_in *)&ifr.ifr_addr)->sin_family = AF_INET;
		((struct sockaddr_in *)&ifr.ifr_addr)->sin_addr = addr;
		if (ifp->if_control == NULL ||
		    if_ioctl((netif_t)ifp, SIOCADDMULTI, (void *)ifrp) != 0) {
			ia->ia_multiaddrs = inm->inm_next;
			m_free(m);
			inm = NULL;
		} else
			igmp_joingroup(inm);
	}
	splx(s);
	return (inm);
}

in_delmulti(inm)
	register struct in_multi *inm;
{
	register struct in_multi **p;
	struct ifreq ifr;
	int s = splnet();

	if (--inm->inm_refcount == 0) {
		igmp_leavegroup(inm);
		for (p = &inm->inm_ia->ia_multiaddrs;
		     *p != inm;
		     p = &(*p)->inm_next)
			continue;
		*p = (*p)->inm_next;
		((struct sockaddr_in *)&ifr.ifr_addr)->sin_family = AF_INET;
		((struct sockaddr_in *)&ifr.ifr_addr)->sin_addr = inm->inm_addr;
		if_ioctl((netif_t)inm->inm_ifp, SIOCDELMULTI, (void *)&ifr);
		m_free(dtom(inm));
	}
	splx(s);
}
#endif	MULTICAST

#endif /* INET */
