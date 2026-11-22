/*
 * machdep/sparc/time_stamp.h -- SPARC timestamp format (plan 810 test header, plan 811 in 07; authored, D024).
 * Candidate: TS_FORMAT follows i386.  The original has no _ts_tick_count and has
 * _event_get, but no shared code branches on the TS_FORMAT value, so the bytes
 * do not decide it (plan 810.1).
 */

/*
 * The lines marked "(Darwin)" are the same as machdep/i386/time_stamp.h:41 of Darwin 0.1
 * (kernel-1), whose notices are:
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

/* 
 * Copyright (c) 1988 NeXT, Inc.
 */ 

#ifndef _MACHDEP_SPARC_TIME_STAMP_
#define _MACHDEP_SPARC_TIME_STAMP_

#define TS_FORMAT TS_FORMAT_NeXT	/* (Darwin) */

#endif	/* _MACHDEP_SPARC_TIME_STAMP_ */
