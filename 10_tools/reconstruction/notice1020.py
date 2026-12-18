#!/usr/bin/env python3
"""notice1020.py -- plan 1020 (D358): the notice edits of the 23 files of 07_kernel whose text follows a reference file (plan 1019).
Comments only: the code after the edited head is copied byte for byte.  The notices are read from the upstream files (line ranges below,
trailing blanks included); a main file and its m68k/common/sparc derivatives get the same block, so the derived-file checks keep holding.
  python3 10_tools/reconstruction/notice1020.py build OUTDIR   write OUTDIR/<path> for the 23 files from the pinned plan 1019 texts in 07_kernel
  python3 10_tools/reconstruction/notice1020.py table OUTDIR OUT.json   the reverse table (pre1020.json): pinned hashes and the old head lines
"""
import sys, os, json, hashlib, re

U = '01_resources/upstream/'
D, X = U + 'darwin01/kernel/', U + 'nextmach/mk-108.1/'
K = '07_kernel/'
SP, MK, CM = K + 'v183.34/sparc/src/', K + 'v183.34/m68k/src/', K + 'v183.34/common/src/'
MODIFIED = '/* Modified 2026-12-18: see 07_kernel/MODIFICATIONS.md */\n'

# the project comments that replace the old ones (H: whole head; the old head is everything before the first blank line after the comment)
MACH_LOADER = '''/*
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
'''
MINIMON = '''/*
 * kern/miniMon.c -- the kernel mini-monitor (plan 239; notices and this
 * comment plan 1020, D358).
 *
 * The functions follow Darwin 0.1 kernel/kern/miniMon.c (the notices
 * above are from that file), some with other names: mm_match
 * (commandcmp), mm_parse (miniMonParseLine), mm_getline
 * (miniMonGetLine), miniMonInit, miniMonLoop in part, mm_help
 * (miniMonHelp), safe_prf and mm_gdb (miniMonTryGdb) (plan 1019).  The
 * result was checked against the OPENSTEP 4.2 x86 kernel object
 * [0x1600cc, 0x160478) and its data (D024).  Types come from
 * kern/miniMonPrivate.h.
 */
'''
MEM = '''/*
 * i386 memory special files /dev/mem, /dev/kmem and /dev/null
 * (plan 246; notices and this comment plan 1020, D358).
 *
 * mmread, mmwrite and mmrw follow Darwin 0.1
 * kernel/bsd/dev/i386/mem.c (the notices above are from that file),
 * local names included (plan 1019); the result was checked against the
 * OPENSTEP 4.2 kernel bytes (D024).
 */
'''
STARTUP_X86 = '''/*
 * machdep/i386/unix_startup.c -- BSD data structures and the buffer
 * pool at boot (plan 259; notices and this comment plan 1020, D358).
 *
 * startup and parts of startup_early follow Darwin 0.1
 * kernel/machdep/i386/unix_startup.c (the notices above are from that
 * file), a later form of this code, local names included (plans 1019,
 * 1020).  Checked against the OPENSTEP 4.2 x86 kernel object
 * [0x193a98, 0x193e58) (D024); the sizing and allocation may also
 * resemble the earlier form in NeXTMach next/machdep.c.
 */
'''
STARTUP_SPARC = '''/*
 * machdep/sparc/unix_startup.c -- SPARC: BSD data structures and the buffer pool at boot (plans 958-959, D272, D273;
 * notices and this comment plan 1020, D358).
 *
 * The body of startup follows the 07 x86 machdep/i386/unix_startup.c, which follows Darwin 0.1
 * kernel/machdep/i386/unix_startup.c (the notices above are from that file; machdep/ppc/unix_startup.c of Darwin 0.1
 * has a part of the same text), local names included; parts of startup_early follow buffer_map_sizer there (plan
 * 1019).  Lines marked plan 958 differ from the x86 file.  The text was checked against the original SPARC mach_kernel
 * bytes (D024, D237): startup_early [0xf00aa940, 0xf00aaaf4) and startup [0xf00aaaf4, 0xf00aaf0c), data [0xf011c058,
 * 0xf011c138).
 */
'''
VTRIP = '''/*
 * if_vtrip.c - IP and IEEE 802.2 null SAP over token ring (plans 377, 381; D054; notice and this comment plan 1020,
 * D358).
 *
 * vtrip_control (both), parts of vtrip_output and vtrip_getbuf and the private-data accessors follow NeXTMach mk-108.1
 * net/if_venip.c, the Ethernet counterpart, with renamed identifiers (the notice above is from that file; plan 1019).
 * The rest was written from the OPENSTEP 4.2 kernel bytes, and the whole was checked against them (D024,
 * __text [0x11fb84, 0x1209ea), __const [0x1d11d8, 0x1d1209), __data [0x1db870, 0x1db91b)).  No reference tree has a file
 * of this name; the name is inferred from the link order (after net/if_venip.c, before net/netbuf.c) and the "if_vtrXX
 * modules" comment of <net/tokensr.h>.
 */
'''
PCB_OLD = ''' * Authored for this project (D024, D237; plans 1007-1009; D345-D347):
 * written from the original SPARC bytes; the function order of no
 * reference pcb.c is this one, and no reference text is used.  The types
'''
PCB_NEW = ''' * Authored for this project (D024, D237; plans 1007-1009; D345-D347):
 * written from the original SPARC bytes; the function order of no
 * reference pcb.c is this one.  pcb_module_init, thread_setstatus,
 * pcb_init, thread_userstack, thread_entrypoint and stack_detach have
 * the form of Darwin 0.1 kernel/machdep/i386/pcb.c and
 * kernel/machdep/ppc/pcb.c (the notices above are from the i386 file;
 * the ppc file has the first one only); whether that is a common
 * ancestor or the form the bytes require is not decided (plans
 * 1019-1020, D358).  The types
'''
ZS_OLD = ''' * plans 973-974 (authored, D024/D237, D293-D294): written from the
 * original OPENSTEP 4.2 SPARC kernel text [0xf00b9654, 0xf00bac54) and
 * its data [0xf011facc, 0xf011fb0c).  The structure, field, macro and
 * static names are provisional (the original keeps no local names).
 */
'''
ZS_NEW = ''' * plans 973-974 (authored, D024/D237, D293-D294): written from the
 * original OPENSTEP 4.2 SPARC kernel text [0xf00b9654, 0xf00bac54) and
 * its data [0xf011facc, 0xf011fb0c).  The structure, field, macro and
 * static names are provisional (the original keeps no local names).
 *
 * The output low-water block of zsstart, the ioctl and modem-control
 * cases and the two bit converters have the form of NeXTMach mk-108.1
 * nextdev/zs.c, nextdev/km.c and bsd/tty_pty.c (the notices above are
 * from those files); whether that is common BSD tty driver text or the
 * form the bytes require is not decided (plans 1019-1020, D358).
 */
'''
US_OLD = ''' * the signal frame are read from the bytes; machdep/sparc/thread.h keeps its plan 810 placeholder pcb.  The 07
 * x86 machdep/i386/unix_signal.c (project text) was consulted for the arrangement only.
 */
'''
US_NEW = ''' * the signal frame are read from the bytes; machdep/sparc/thread.h keeps its plan 810 placeholder pcb.  The 07
 * x86 machdep/i386/unix_signal.c was consulted for the arrangement.  The signal-stack choice and the SIGILL reset
 * block of sendsig have the form of NeXTMach mk-108.1 next/machdep.c, which that x86 file follows (the notices above
 * are from next/machdep.c); whether that is common BSD text or the form the bytes require is not decided (plans
 * 1019-1020, D358).
 */
'''
UX_OLD = ''' * Copyright (c) 1987, 1988, 1989 NeXT, Inc.
 */
'''

MIXED = {
    'bsd/kern/kern_proc.c': ('The text of fixjobc, orphanpg and pgfind and parts of enterpgrp\n * follow Darwin 0.1 kernel/bsd/kern/kern_proc.c, comments included\n * (plan 1019)',
                             D + 'bsd/kern/kern_proc.c', [(1, 23), (25, 59)]),
    'bsd/kern/kern_exec.c': ('load_return_to_errno follows Darwin 0.1 kernel/bsd/kern/kern_exec.c\n * (plan 1019)',
                             D + 'bsd/kern/kern_exec.c', [(1, 23), (25, 31), (65, 103)]),
    'vm/vnode_pager.c': ('pagerfile_lookup, pagerfile_bmap, vnode_pager_deallocpage,\n * vnode_pager_truncate and visit_file are closer to Darwin 0.1\n * kernel/vm/vnode_pager.c than to NeXTMach (plan 1019)',
                         D + 'vm/vnode_pager.c', [(1, 23), (25, 30)]),
}
HEAD = [  # (relative path, roots, upstream notice ranges, new project comment)
    ('kern/mach_loader.c', (K + 'src/', SP), [(D + 'kern/mach_loader.c', 1, 23), (D + 'kern/mach_loader.c', 25, 35)], MACH_LOADER),
    ('kern/miniMon.c', (K + 'src/', SP), [(D + 'kern/miniMon.c', 1, 23), (D + 'kern/miniMon.c', 25, 34)], MINIMON),
    ('machdep/i386/mem.c', (K + 'src/', SP), [(D + 'bsd/dev/i386/mem.c', 1, 23), (D + 'bsd/dev/i386/mem.c', 25, 65)], MEM),
    ('machdep/i386/unix_startup.c', (K + 'src/',), [(D + 'machdep/i386/unix_startup.c', 1, 23), (D + 'machdep/i386/unix_startup.c', 25, 34)], STARTUP_X86),
    ('machdep/sparc/unix_startup.c', (SP,), [(D + 'machdep/i386/unix_startup.c', 1, 23), (D + 'machdep/i386/unix_startup.c', 25, 34)], STARTUP_SPARC),
    ('bsd/net/if_vtrip.c', (K + 'src/', SP), [(X + 'net/if_venip.c', 1, 3)], VTRIP),
    ('machdep/sparc/pcb.c', (SP,), [(D + 'machdep/i386/pcb.c', 1, 23), (D + 'machdep/i386/pcb.c', 25, 34)], (PCB_OLD, PCB_NEW)),
    ('bsd/dev/sparc/zs_async.c', (SP,), [(X + 'nextdev/zs.c', 1, 1), (X + 'nextdev/zs.c', 14, 18), (X + 'nextdev/km.c', 1, 1),
                                         (X + 'bsd/tty_pty.c', 1, 6), (X + 'bsd/tty_pty.c', 40, 46)], (ZS_OLD, ZS_NEW)),
    ('machdep/sparc/unix_signal.c', (SP,), [(X + 'next/machdep.c', 1, 3), (X + 'next/machdep.c', 92, 98)], (US_OLD, US_NEW)),
]
SIGNAL_X86 = K + 'src/machdep/i386/unix_signal.c'
ROOTS_MIXED = {'bsd/kern/kern_proc.c': (K + 'src/', MK, SP), 'bsd/kern/kern_exec.c': (K + 'src/', MK, SP), 'vm/vnode_pager.c': (K + 'src/', CM, SP)}
PRE = {  # the plan 1019 texts (SHA-256 prefixes)
    K + 'src/kern/mach_loader.c': 'a44b9004', SP + 'kern/mach_loader.c': 'b67629e2', K + 'src/kern/miniMon.c': 'ddd67135', SP + 'kern/miniMon.c': 'f2c82c96',
    K + 'src/machdep/i386/mem.c': 'cd6e6c4e', SP + 'machdep/i386/mem.c': '0ca4ed61', K + 'src/machdep/i386/unix_startup.c': '7077a7a8',
    SP + 'machdep/sparc/unix_startup.c': 'dfb6cea4', K + 'src/bsd/net/if_vtrip.c': 'a860dd46', SP + 'bsd/net/if_vtrip.c': '55393b9c',
    SP + 'machdep/sparc/pcb.c': '42aab3f0', SP + 'bsd/dev/sparc/zs_async.c': 'efc01ded', SP + 'machdep/sparc/unix_signal.c': '86f185db',
    SIGNAL_X86: '0bc1224c', K + 'src/bsd/kern/kern_proc.c': '9a492c83', MK + 'bsd/kern/kern_proc.c': 'eaa95fbc', SP + 'bsd/kern/kern_proc.c': '6c6974d4',
    K + 'src/vm/vnode_pager.c': 'bfb2d9af', CM + 'vm/vnode_pager.c': 'f803f98c', SP + 'vm/vnode_pager.c': 'e8bb1621',
    K + 'src/bsd/kern/kern_exec.c': 'ce184603', MK + 'bsd/kern/kern_exec.c': '6e3d4ded', SP + 'bsd/kern/kern_exec.c': '3cb6e5d8'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rd(p):
    return open(p, encoding='latin1', newline='').read()


def lines(p, a, b):
    """lines a..b of an upstream file byte for byte; the range must be whole comments."""
    t = ''.join(x + '\n' for x in rd(p).split('\n')[a - 1:b])
    assert re.fullmatch(r'(\s*/\*(?:(?!\*/).)*\*/\s*)+', t, re.S), (p, a, b)
    return t


def head_end(t):
    """the offset behind the first comment of the file, which must start at offset 0 and end its line."""
    assert t.startswith('/*')
    e = t.index('*/') + 2
    assert t[e] == '\n', t[e:e + 10]
    return e + 1


def build_head(t, notices, new):
    e = head_end(t)
    old = t[:e]
    if isinstance(new, tuple):
        assert old.count(new[0]) == 1
        new = old.replace(new[0], new[1])
    n = [lines(*x) for x in notices]
    return n[0] + '\n' + MODIFIED + '\n' + ''.join(x + '\n' for x in n[1:]) + new + t[e:]


def build_mixed(t, rel):
    """the block behind the first notice comment of the file (the form of the plan 872 block of kern_clock.c)."""
    what, up, ranges = MIXED[rel]
    e = head_end(t)
    b = '/*\n * %s; its notices are (plan 1020, D358):\n */\n' % what + ''.join(lines(up, a, z) for a, z in ranges) + MODIFIED + \
        '/* end of the notices of plan 1020 */\n'
    return t[:e] + b + t[e:]


def build_signal(t):
    assert t.count(UX_OLD) == 1
    return t.replace(UX_OLD, UX_OLD + lines(X + 'next/machdep.c', 92, 98))


def plan():
    """[(path, function of the old text)] for the 23 files."""
    r = []
    for rel, roots, notices, new in HEAD:
        r += [(q + rel, lambda t, n=notices, w=new: build_head(t, n, w)) for q in roots]
    for rel, roots in ROOTS_MIXED.items():
        r += [(q + rel, lambda t, x=rel: build_mixed(t, x)) for q in roots]
    r.append((SIGNAL_X86, build_signal))
    assert len(r) == 23 and {p for p, _ in r} == set(PRE)
    return r


def reverse(old, new):
    """one hunk: (start, end, old lines): new lines [start, end) replaced by the old lines give the old text."""
    a, b = old.split('\n'), new.split('\n')
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    j = 0
    while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
        j += 1
    assert b[:i] + a[i:len(a) - j] + b[len(b) - j:] == a
    return i, len(b) - j, a[i:len(a) - j]


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'build':
        for p, f in plan():
            old = rd(p)
            assert sha(old.encode('latin1')).startswith(PRE[p]), p
            q = os.path.join(a[1], p)
            assert not os.path.exists(q), q
            os.makedirs(os.path.dirname(q), exist_ok=True)
            n = f(old)
            open(q, 'w', encoding='latin1', newline='').write(n)
            print(p, sha(n.encode('latin1'))[:8], old.count('\n'), '->', n.count('\n'))
    elif len(a) == 3 and a[0] == 'table':
        assert not os.path.exists(a[2]), a[2]
        T = {}
        for p, f in plan():
            old, new = rd(p), rd(os.path.join(a[1], p))
            assert sha(old.encode('latin1')).startswith(PRE[p]) and f(old) == new, p
            i, j, o = reverse(old, new)
            T[p] = dict(pre_sha256=sha(old.encode('latin1')), post_sha256=sha(new.encode('latin1')), start=i, end=j, old=o)
        json.dump(T, open(a[2], 'w'), indent=1)
        print(a[2], len(T))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
