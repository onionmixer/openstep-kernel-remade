#!/usr/bin/env python3
"""common_18334.py -- plans 822/824/830/832/837/848 (D186, D187, D191, D193, D195, D201): the marker convention of the 183.34 common overlay
(07_kernel/v183.34/common).

A changed line of a 07 main file is kept unmarked and wrapped (N = the plan that added it):
    #if\t!m68k && !sparc\t/* plan N (183.34) */
    <07 main line>
    #else\t/* plan N (183.34) */
    <183.34 line>\t/* plan N (183.34): plan P Vn */      (P = PROBE[N], the probe plan of the variant; plan 830)
    #endif\t/* plan N (183.34) */
An inserted line carries the same suffix.  strip() removes marked lines (all, or those of plans after newer_than),
giving the earlier file byte for byte; view() keeps the #else side and removes the suffixes (giving the 183.34 text
that m68k and SPARC compile).
Plan 837 (D196): a comment block that cannot carry a suffix on each line (a license notice) is written as
    /* plan N (183.34) begin: ... */
    <lines>
    /* plan N (183.34) end */
strip() removes the whole block (for plans after newer_than), view() and view_lines() drop only the two delimiter lines.
Blocks are closed, not nested, outside the #if/#else/#endif wrappers, and hold no other 183.34 marker.
Plan 848 (D201): spec_vnodeops.c, the spec_open VBLK case (plan 847 s01; 7 main lines wrapped, a 6-line 183.34 side).
"""
PLANS = (822, 824, 830, 832, 837, 848)
PROBE = {822: 821, 824: 821, 830: 829, 832: 831, 837: 836, 848: 847}       # plan 830 (D191): the probe plan named in the suffix


def mark(plan):
    return 'plan %d (183.34)' % plan


def if_line(plan):
    return '#if\t!m68k && !sparc\t/* %s */' % mark(plan)


def else_line(plan):
    return '#else\t/* %s */' % mark(plan)


def endif_line(plan):
    return '#endif\t/* %s */' % mark(plan)


MARK = mark(822)                    # plan 822 names, kept
IF, ELSE, ENDIF = if_line(822), else_line(822), endif_line(822)
FROM = 822                          # the first plan of the common overlay

# common overlay path -> (probe variant, marked lines, first plan)
COMMON = {'src/bsd/kern/kern_descrip.c': ('V1', 16, 822), 'src/bsd/kern/kern_exit.c': ('V3', 4, 822), 'src/kern/callout.c': ('V4', 4, 822),
          'src/bsd/kern/kern_clock.c': ('V5', 4, 822), 'src/bsd/kern/subr_prf.c': ('V6', 4, 822), 'src/bsd/netinet/raw_ip.c': ('V8a', 9, 822),
          'src/bsd/kern/vfs_syscalls.c': ('V9.4', 6, 822),
          'src/bsd/kern/tty.c': ('V2', 8, 824),                       # plan 824 (D187)
          'src/bsd/net/if_venip.c': ('w03', 4, 830),                  # plan 830 (D191): plan 829 w03
          'src/vm/vm_pager.c': ('w01+', 12, 832), 'src/vm/vm_pager.h': ('w01+', 4, 832),     # plan 832 (D193): plan 831 (plan 829 w01
          'src/vm/vnode_pager.h': ('w01+', 4, 832), 'src/vm/vnode_pager.c': ('w01+', 4, 832),  # + the boolean_t vnode_dealloc definition)
          'src/bsd/netinet/tcp_output.c': ('y01', 46, 837),            # plan 837 (D195, D196): 10 code lines + the 36-line Net/2 notice block
          'src/bsd/specfs/spec_vnodeops.c': ('s01', 9, 848)}           # plan 848 (D201): plan 847 s01 (3 wrapper lines + 6)
M68K = ('src/bsd/kern/kern_exit.c', 'src/bsd/kern/kern_clock.c', 'src/bsd/kern/subr_prf.c',   # m68k overlay copies with the same lines
        'src/bsd/net/if_venip.c',                                                              # plan 830 (D191)
        'src/vm/vm_pager.c')                                                                   # plan 832 (D193)
COMMON_MARKERS = {mark(p): {k: v[1] for k, v in COMMON.items() if v[2] == p} for p in PLANS}


def files_of(plan):
    """common files first staged by plan, in COMMON order."""
    return [k for k, v in COMMON.items() if v[2] == plan]


def suffix(variant, plan=822):
    return '\t/* %s: plan %d %s */' % (mark(plan), PROBE[plan], variant)


def wrap(old_lines, new_lines, variant, plan=822):
    """the marked replacement of old_lines (kept unmarked) by new_lines."""
    return [if_line(plan)] + list(old_lines) + [else_line(plan)] + [l + suffix(variant, plan) for l in new_lines] + [endif_line(plan)]


def plans_in(line):
    return [p for p in PLANS if mark(p) in line]


def _blocks(lines):
    """plan 837: {line index: plan} of the lines owned by begin/end blocks (delimiters and interior); checked."""
    own, cur, wrap = {}, None, None
    for i, l in enumerate(lines):
        w = [p for p in PLANS if l in (if_line(p), else_line(p), endif_line(p))]
        if w:
            assert cur is None, 'begin/end block around a 183.34 wrapper line'
            wrap = None if l == endif_line(w[0]) else w[0]
            continue
        b = [p for p in PLANS if mark(p) + ' begin' in l]
        e = [p for p in PLANS if mark(p) + ' end' in l]
        if b:
            assert cur is None and wrap is None and not e and len(b) == 1, ('bad begin', i + 1)
            cur = b[0]
            own[i] = cur
        elif e:
            assert cur is not None and e == [cur], ('end without its begin', i + 1)
            own[i] = cur
            cur = None
        elif cur is not None:
            assert not plans_in(l), ('183.34 marker inside a begin/end block', i + 1)
            own[i] = cur
    assert cur is None, 'unclosed begin/end block'
    return own


def _delims(lines, own):
    return {i for i in own if mark(own[i]) + ' begin' in lines[i] or mark(own[i]) + ' end' in lines[i]}


def strip(text, newer_than=None):
    """the file without the marked lines of the registered plans (all, or only those of plans > newer_than)."""
    out = []
    lines = text.split('\n')
    own = _blocks(lines)                             # plan 837
    for i, l in enumerate(lines):
        if i in own:
            if newer_than is None or own[i] > newer_than:
                continue
            out.append(l)
            continue
        ps = plans_in(l)
        if ps and (newer_than is None or any(p > newer_than for p in ps)):
            continue
        out.append(l)
    return '\n'.join(out)


def view(text):
    """the 183.34 side: #else branches kept, wrapped originals dropped, suffixes removed."""
    out, state, cur = [], None, None
    lines = text.split('\n')
    own = _blocks(lines)                             # plan 837
    dl = _delims(lines, own)
    for i, l in enumerate(lines):
        if i in own:
            if i not in dl:
                out.append(l)
            continue
        hit = [p for p in PLANS if l in (if_line(p), else_line(p), endif_line(p))]
        if hit:
            p = hit[0]
            if l == if_line(p):
                assert state is None, 'nested 183.34 block'
                state, cur = 'old', p
            elif l == else_line(p):
                assert state == 'old' and cur == p, 'block plans differ'
                state = 'new'
            else:
                assert state == 'new' and cur == p, 'block plans differ'
                state, cur = None, None
            continue
        if state == 'old':
            assert not plans_in(l)
            continue
        ps = plans_in(l)
        if ps:
            assert len(ps) == 1 and (state is None or ps[0] == cur), l
            k = l.index('\t/* ' + mark(ps[0]) + ': plan %d ' % PROBE[ps[0]])   # plan 830: the plan's probe number
            assert l.endswith(' */') and l.count(mark(ps[0])) == 1, l
            l = l[:k]
        out.append(l)
    assert state is None, 'unclosed 183.34 block'
    return '\n'.join(out)


def view_lines(text):
    """plan 832: the 1-based line numbers of text that view() keeps, in order (view line k comes from text line
    view_lines(text)[k - 1]); used to map compiler diagnostics of a staged file back to the 183.34 file."""
    out, state = [], None
    lines = text.split('\n')
    own = _blocks(lines)                             # plan 837
    dl = _delims(lines, own)
    for i, l in enumerate(lines):
        if i in own:
            if i not in dl:
                out.append(i + 1)
            continue
        hit = [p for p in PLANS if l in (if_line(p), else_line(p), endif_line(p))]
        if hit:
            p = hit[0]
            state = 'old' if l == if_line(p) else ('new' if l == else_line(p) else None)
            continue
        if state == 'old':
            continue
        out.append(i + 1)
    return out
