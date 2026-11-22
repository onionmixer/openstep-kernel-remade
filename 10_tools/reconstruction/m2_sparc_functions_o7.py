#!/usr/bin/env python3
"""m2_sparc_functions_o7.py -- plan 807 (M2-SPARC-12): rule C, a call whose delay slot is 'add simm,%o7,%o7'
continues at call + 8 + simm, and the plan 806 judgement run again.

  python3 10_tools/reconstruction/m2_sparc_functions_o7.py TABLE.tsv RECORD.json

analyze_c() is the plan 804 analyze() with rule C behind a flag.  The plan 805 judge() is used unchanged; its module
name `analyze` is rebound only while it runs (try/finally).  Reproduction: with every analysis checked against the
plan 804 analyze() (flag off), the plan 806 table must come out byte for byte.  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, collections, bisect, io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions as F4
import m2_sparc_functions_ext as X
import m2_sparc_functions_lit as LIT
from m2_sparc_data_owner import writes

T806 = '06_reconstruction/sparc-functions-lit.tsv'
T806_SHA = '7802406e91dceb1972cd2a533410ba13bba21bf8f5e19ca12520640752d42232'
R806 = '09_validation/reconstruction/m2-sparc-functions-lit-20261113.json'
R806_SHA = '61ac080d7f6bbd6a28e984a727d0e792acfd58091e89f9ee84faa65e763d1c02'
NOTE = '# plan 807: plan 806 judgement with rule C (call slot add simm,%o7,%o7 moves the continuation); confirmed = closed under that model'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m2_sparc_functions_o7.py) ----
def o7_shift(W, i):
    """immediate of 'add simm,%o7,%o7' in the slot of row i when row i links %o7 (call, or jmpl rd=15), else None."""
    w, s = W[i], W[i + 1]
    links = w >> 30 == 1 or (w >> 30 == 2 and (w >> 19) & 0x3f == 0x38 and (w >> 25) & 31 == 15)
    if not links or s >> 30 != 2 or (s >> 19) & 0x3f != 0 or (s >> 25) & 31 != 15 or (s >> 14) & 31 != 15 or not (s >> 13) & 1:
        return None
    k = s & 0x1fff
    return k - 0x2000 if k & 0x1000 else k


def analyze_c(code, e, end, entries, rule_c=True):
    """plan 804 analyze() with rule C (plan 807.2 step 1) when rule_c."""
    W, K, T, n = code.W, code.K, code.T, code.n
    normal, slot, meta, tabc = set(), set(), set(), set()
    edges, flags = [], collections.Counter()
    todo = [e]
    inside = lambda j: e <= j < end

    def go(frm, j, how):
        edges.append((frm, j, how))
        if not 0 <= j < n:
            flags['outside'] += 1
        elif not inside(j):
            flags['tail branch' if how in ('branch', 'table') and j in entries else
                  'falls into entry' if j in entries else 'outside'] += 1
        elif j not in normal:
            todo.append(j)

    def do_slot(i):
        s = i + 1
        edges.append((i, s, 'slot'))
        if not inside(s):
            flags['outside'] += 1
            return None
        slot.add(s)
        if code.invalid[s]:
            flags['invalid row'] += 1
        if K[s] is not None:
            flags['transfer in slot'] += 1
        return s

    while todo:
        i = todo.pop()
        if i in normal:
            continue
        normal.add(i)
        if code.invalid[i]:
            flags['invalid row'] += 1
            continue
        k = K[i]
        if k is None or k == 'ticc':
            go(i, i + 1, 'fall')
        elif k == 'rett' or k == 'ret':
            do_slot(i)
        elif k in ('call', 'rcall'):
            s = do_slot(i)
            if s is None:
                continue
            wr = writes(W[s])
            if wr is None or 15 in wr:
                sh = o7_shift(W, i) if rule_c else None
                c = None if sh is None or sh % 4 else i + 2 + sh // 4
                if c is None or (i + 2) in code.unimp or c in code.unimp:
                    flags['call return unresolved'] += 1
                    continue
                go(i, c, 'return')
                continue
            c = i + 2
            if code.is_meta(c):
                if inside(c):
                    meta.add(c)
                else:
                    flags['outside'] += 1
                c += 1
            go(i, c, 'return')
        elif k == 'tjmp':
            do_slot(i)
            for w in code.tabjmp[i]:
                if inside(w):
                    tabc.add(w)
                else:
                    flags['outside'] += 1
                go(i, (W[w] - code.base) // 4, 'table')
        elif k == 'ijmp':
            do_slot(i)
            flags['indirect jump'] += 1
        elif k == 'cond':
            do_slot(i)
            go(i, T[i], 'branch')
            go(i, i + 2, 'fall')
        elif k == 'cond,a':
            do_slot(i)
            go(i, T[i], 'branch')
            go(i, i + 2, 'fall')
        elif k == 'ba':
            do_slot(i)
            go(i, T[i], 'branch')
        elif k == 'ba,a':
            go(i, T[i], 'branch')
        elif k == 'bn':
            do_slot(i)
            go(i, i + 2, 'fall')
        elif k == 'bn,a':
            go(i, i + 2, 'fall')
        else:
            raise AssertionError(k)
    covered = normal | slot | meta | tabc
    uncovered = sum(1 for j in range(e, end) if j not in covered)
    if uncovered:
        flags['unreached rows'] += uncovered
    return dict(normal=normal, slot=slot, meta=meta, tabc=tabc, edges=edges, flags=flags)


def same(a, b):
    return all(a[k] == b[k] for k in ('normal', 'slot', 'meta', 'tabc', 'edges', 'flags'))


def checked(stats):
    """analyze stand-in that runs plan 804 analyze() and analyze_c(rule_c=False) and asserts equal results."""
    def f(code, e, end, entries):
        a = F4.analyze(code, e, end, entries)
        b = analyze_c(code, e, end, entries, rule_c=False)
        assert same(a, b), (e, end)
        stats['calls'] += 1
        return a
    return f


def run_judge(c, E, literal, fn):
    old = X.analyze
    X.analyze = fn
    try:
        return X.judge(c, E, literal=literal)
    finally:
        X.analyze = old


def main(tsv_out, json_out):
    assert sha(T806) == T806_SHA and sha(R806) == R806_SHA
    c = X.load()
    code, rows = c.code, c.rows
    t806 = list(csv.DictReader((l for l in open(T806) if not l.startswith('#')), delimiter='\t'))
    E = [c.idx(int(x['entry'], 16)) for x in t806]
    assert E == sorted(E)
    src = {c.idx(int(x['entry'], 16)): x['entry_source'] for x in t806}
    kinds = {c.idx(int(x['entry'], 16)): x['kinds'] for x in t806}
    literal = {c.idx(int(x['entry'], 16)) for x in t806 if x['cls'] == 'text literal'}
    cols = ['entry', 'end', 'rows', 'names', 'kinds', 'cls', 'verdict', 'reasons', 'object_row', 'entry_source']

    # reproduction with every analysis checked
    stats = collections.Counter()
    J0 = run_judge(c, E, literal, checked(stats))
    assert J0['passed']
    buf = io.StringIO()
    X.write_tsv(buf, X.table_rows(c, J0, src.get, kinds.get), LIT.NOTE, cols)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == T806_SHA, 'plan 806 table not reproduced'

    # rule C sites
    W, K = code.W, code.K
    sites = [i for i in range(code.n - 1) if K[i] in ('call', 'rcall') and o7_shift(W, i) is not None]
    J = run_judge(c, E, literal, analyze_c)
    if not J['passed']:
        print(json.dumps(dict(validation_wrong=J['vwrong'][:10], validation_confirmed=J['vconf'], removal_fail=J['rem_fail'][:10],
                              insertion_fail=J['ins_fail'][:10]), indent=1))
        sys.exit('plan 807: tests failed; nothing written')
    containing = {E[bisect.bisect_right(E, i) - 1] for i in sites}
    for e in J0['confirmed']:
        assert e in J['confirmed'] and J0['ends'][e] == J['ends'][e], hex(rows[e][0])
    changed_inc = []
    for e in E:
        if e in containing:
            continue
        assert J0['out'].get(e) == J['out'].get(e), hex(rows[e][0])
        if e in J0['inc'] and J0['inc'][e] != J['inc'][e]:
            changed_inc.append(['%#x' % rows[e][0], J0['inc'][e], J['inc'][e]])
    site_rec = []
    for i in sites:
        sh = o7_shift(W, i)
        e = E[bisect.bisect_right(E, i) - 1]
        site_rec.append(dict(call='%#x' % rows[i][0], kind=K[i], shift=sh, continuation='%#x' % (c.t0 + 4 * (i + 2 + sh // 4)),
                             continuation_row=rows[i + 2 + sh // 4][1], candidate='%#x' % rows[e][0],
                             before=J0['out'][e][1], after=J['out'][e][1]))
    fn = [e for e in E if J['cls'][e] == 'function']
    cb = sum(4 * (J['ends'][e] - e) for e in fn if e in J['confirmed'])
    newc = sorted(e for e in J['confirmed'] if e not in J0['confirmed'])
    summary = dict(entries=len(E), functions=len(fn), sites=len(sites), containing=len(containing),
                   confirmed=sum(1 for e in fn if e in J['confirmed']), confirmed_bytes=cb, confirmed_percent=round(100 * cb / (c.t1 - c.t0), 2),
                   unconfirmed=sum(1 for e in fn if e not in J['confirmed']), newly_confirmed=len(newc),
                   still_unconfirmed_containing=sorted('%#x' % rows[e][0] for e in containing if e not in J['confirmed']),
                   reasons=dict(collections.Counter(w for e, (ok, why) in J['out'].items() if not ok and J['cls'][e] == 'function' for w in why)),
                   validation=len(J['vfun']), validation_confirmed=J['vconf'], validation_wrong=len(J['vwrong']),
                   removal=J['rem_n'], removal_fail=len(J['rem_fail']), insertion=J['ins_n'], insertion_fail=len(J['ins_fail']),
                   reproduced_806=True, checked_analyses=stats['calls'], incoming_changed_elsewhere=len(changed_inc))
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x)) for x in
             ('m2_sparc_functions_o7.py', 'm2_sparc_functions_lit.py', 'm2_sparc_functions_ext.py', 'm2_sparc_functions.py',
              'm2_sparc_data_owner.py', 'm2_sparc_boundaries.py', 'macho_obj.py')}
    inputs = dict(X.INPUTS)
    inputs.update({T806: T806_SHA, R806: R806_SHA})
    rec = dict(plan=807, note=NOTE[2:], summary=summary, inputs=inputs, tools=tools, sites=site_rec, incoming_changed=changed_inc,
               newly_confirmed=['%#x' % rows[e][0] for e in newc])
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    with open(tsv_out, 'w') as f:
        X.write_tsv(f, X.table_rows(c, J, src.get, kinds.get), NOTE, cols)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
