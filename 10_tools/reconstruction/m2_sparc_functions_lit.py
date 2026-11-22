#!/usr/bin/env python3
"""m2_sparc_functions_lit.py -- plan 806 (M2-SPARC-11): use classes of the strict code pointers to non-entry __text
rows, text string literals (rule S) and code starts passed as call arguments (rule B), and the plan 805 judgement
run again with the entries plan 797 + A + B + S (S as "text literal").

  python3 10_tools/reconstruction/m2_sparc_functions_lit.py TABLE.tsv RECORD.json

The automatic use class is conservative (plan 806.2 step 1): "call argument" or "other".  Rule S needs the byte
grammar of plan 806.2 step 2; rule B needs a call-argument use and rule A (2)-(6) and not S.  Without B and S the
pipeline must reproduce the plan 805 table byte for byte.  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, collections, bisect, io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_sparc_functions_ext as X
from m2_sparc_data_owner import scan, transfer, slot_start_allowed, writes

T805 = '06_reconstruction/sparc-functions-ext.tsv'
T805_SHA = '6f9b6a821c4b530b0aae134d63aaa0b4b24da1eb0408101adb16ac7bedbdd899'
NOTE = '# plan 806: plan 805 judgement with entries plan 797 + A + B (code pointer argument) + S (text literal); confirmed = closed under that model'
O_REGS = set(range(8, 14))
WINDOW = 8
EXPECTED_ARG = {0xf0095004, 0xf00950cc, 0xf0095508, 0xf00ea3c8, 0xf00f2974}     # plan 806.1 (read from the listing)
ALLOWED = set(range(0x20, 0x7f)) | {0x09, 0x0a}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m2_sparc_functions_lit.py) ----
def copy_of(w, tracked):
    """destination register when w is a plain copy of a tracked register (or/add with %g0 or immediate 0), else None."""
    if w >> 30 != 2 or (w >> 19) & 0x3f not in (0x00, 0x02):
        return None
    rd, rs1, i = (w >> 25) & 31, (w >> 14) & 31, (w >> 13) & 1
    if i:
        return rd if rs1 in tracked and w & 0x1fff == 0 else None
    rs2 = w & 31
    if rs1 in tracked and rs2 == 0 or rs1 == 0 and rs2 in tracked:
        return rd
    return None


def classify_use(W, K, j):
    """'call argument' or 'other' for the value written by use row j (plan 806.2 step 1)."""
    r = (W[j] >> 25) & 31
    if j >= 1 and K[j - 1] in ('call', 'rcall'):
        return 'call argument' if r in O_REGS else 'other'
    if j >= 1 and K[j - 1] is not None:
        return 'other'                                   # use row in the slot of another transfer
    tracked = {r}

    def step(k):
        cp = copy_of(W[k], tracked)
        wr = writes(W[k])
        if wr is None:
            return False
        if cp is not None:
            tracked.discard(cp)
            tracked.add(cp)
        else:
            tracked.difference_update(wr)
        return True
    for k in range(j + 1, min(j + 1 + WINDOW, len(W))):
        if K[k] in ('call', 'rcall'):
            if k + 1 < len(W) and not step(k + 1):
                return 'other'
            return 'call argument' if tracked & O_REGS else 'other'
        if K[k] is not None or not step(k):
            return 'other'
        if not tracked:
            return 'other'
    return 'other'


def literal_ok(b):
    """plan 806.2 step 2 (3): strings of allowed bytes ended by NUL (first >= 4 bytes) and zero bytes to the end."""
    p, n, first = 0, len(b), True
    while p < n:
        if b[p] == 0 and not first:
            p += 1
            continue
        q = p
        while q < n and b[q] in ALLOWED:
            q += 1
        if q >= n or b[q] != 0 or q - p < (4 if first else 1):
            return False
        first = False
        p = q + 1
    return not first


def main(tsv_out, json_out):
    c = X.load()
    code, n, rows = c.code, c.n, c.rows
    Eset0 = set(c.E797)
    bt, slots, conts = X.flow_sets(code, c.unimp)
    pointed = set(c.data_t)
    A = [i for i in sorted(r for r in pointed if r not in Eset0)
         if not X.rule_a_failures(i, Eset0, code.invalid, pointed, code.K, c.tab_last, bt, slots, conts)]
    E805 = sorted(Eset0 | set(A))
    J805 = X.judge(c, E805)
    assert J805['passed']
    cols = ['entry', 'end', 'rows', 'names', 'kinds', 'cls', 'verdict', 'reasons', 'object_row', 'entry_source']
    buf = io.StringIO()
    X.write_tsv(buf, X.table_rows(c, J805, lambda e: '797' if e in Eset0 else 'A'), X.NOTE, cols)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == T805_SHA == sha(T805), 'plan 805 table not reproduced'

    # strict code pointers to non-entry rows that are not table starts (plan 805 observation)
    W, K = code.W, code.K
    unconf = {c.idx(int(a, 16)) for a in c.r797['unconfirmed_rows']}
    tabset = code.tabword
    ok_start = lambda i: i not in tabset and i not in unconf and (i == 0 or transfer(W[i - 1]) is None or slot_start_allowed(transfer(W[i - 1])))
    refs = scan(W, ok_start, lambda j: j in tabset or j in Eset0 or j in unconf)
    tstart = {c.idx(int(t['start'], 16)) for t in c.r797['tables']}
    rstart = {c.idx(int(t['start'], 16)) for t in c.r797['summary']['rejected_tables']}
    sites = collections.defaultdict(list)
    for i, j, v, kk in refs:
        if c.t0 <= v < c.t1 and v % 4 == 0 and kk == 'addr' and c.idx(v) not in Eset0:
            sites[c.idx(v)].append((i, j))
    T15 = sorted(r for r in sites if r not in tstart and r not in rstart)
    assert len(T15) == 15
    uses = {t: [classify_use(W, K, j) for i, j in sites[t]] for t in T15}
    arg = {t for t in T15 if 'call argument' in uses[t]}
    assert {rows[t][0] for t in arg} == EXPECTED_ARG, sorted(hex(rows[t][0]) for t in arg)

    # rule S
    bound = sorted(set(E805) | set(T15))
    S, s_reject = [], {}
    for t in T15:
        k = bisect.bisect_right(bound, t)
        nxt = bound[k] if k < len(bound) else n
        b = c.b[c.text['offset'] + 4 * t:c.text['offset'] + 4 * nxt]
        f = []
        if t in Eset0 or t in set(A):
            f.append(2)
        if not literal_ok(b):
            f.append(3)
        fa = X.rule_a_failures(t, set(E805), code.invalid, {t}, K, c.tab_last, bt, slots, conts)
        f += [x for x in fa if x in (4, 5, 6)]
        if any(r in bt for r in range(t + 1, nxt)):
            f.append('interior branch target')
        if f:
            s_reject[t] = f
        else:
            S.append(t)
    # rule B
    B, b_reject = [], {}
    for t in T15:
        f = [] if t in arg else [1]
        f += [x for x in X.rule_a_failures(t, set(E805), code.invalid, {t}, K, c.tab_last, bt, slots, conts) if x != 1]
        if t in S:
            f.append(7)
        if f:
            b_reject[t] = f
        else:
            B.append(t)
    E806 = sorted(set(E805) | set(B) | set(S))
    J = X.judge(c, E806, literal=set(S))
    if not J['passed']:
        print(json.dumps(dict(validation_wrong=J['vwrong'][:10], validation_confirmed=J['vconf'], removal_fail=J['rem_fail'][:10],
                              insertion_fail=J['ins_fail'][:10]), indent=1))
        sys.exit('plan 806: tests failed; nothing written')
    # assertions
    for t in S:
        end = J['ends'][t]
        assert not any(t <= d < end for d, _ in J['dest']), 'edge into literal %#x' % rows[t][0]
    for e in J805['confirmed']:
        assert e in J['confirmed'] and J805['ends'][e] == J['ends'][e], hex(rows[e][0])
    containing = {E805[bisect.bisect_right(E805, t) - 1] for t in B + S}
    changed_inc = []
    for e in E805:
        if e in containing:
            continue
        assert J805['ends'][e] == J['ends'][e] and J805['out'].get(e) == J['out'].get(e), hex(rows[e][0])
        if e in J805['inc'] and J805['inc'][e] != J['inc'][e]:
            changed_inc.append(['%#x' % rows[e][0], J805['inc'][e], J['inc'][e]])

    src = lambda e: '797' if e in Eset0 else 'A' if e in set(A) else 'B' if e in set(B) else 'S'
    kinds = lambda e: 'data_pointer' if e in set(A) else 'code_pointer_argument' if e in set(B) else 'text_literal'
    fn = [e for e in E806 if J['cls'][e] == 'function']
    cb = sum(4 * (J['ends'][e] - e) for e in fn if e in J['confirmed'])
    newc = sorted(e for e in J['confirmed'] if e not in J805['confirmed'])
    summary = dict(entries=len(E806), entries_805=len(E805), rule_b=len(B), rule_s=len(S), targets=len(T15),
                   call_argument_targets=len(arg), functions=len(fn), text_literals=sum(1 for e in E806 if J['cls'][e] == 'text literal'),
                   confirmed=sum(1 for e in fn if e in J['confirmed']), confirmed_bytes=cb, confirmed_percent=round(100 * cb / (c.t1 - c.t0), 2),
                   unconfirmed=sum(1 for e in fn if e not in J['confirmed']), newly_confirmed=['%#x' % rows[e][0] for e in newc],
                   literal_bytes=sum(4 * (J['ends'][e] - e) for e in S),
                   reasons=dict(collections.Counter(w for e, (ok, why) in J['out'].items() if not ok and J['cls'][e] == 'function' for w in why)),
                   validation=len(J['vfun']), validation_confirmed=J['vconf'], validation_wrong=len(J['vwrong']),
                   removal=J['rem_n'], removal_fail=len(J['rem_fail']), insertion=J['ins_n'], insertion_fail=len(J['ins_fail']),
                   removal_805=J805['rem_n'], insertion_805=J805['ins_n'], reproduced_805=True, incoming_changed_elsewhere=len(changed_inc))
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x)) for x in
             ('m2_sparc_functions_lit.py', 'm2_sparc_functions_ext.py', 'm2_sparc_functions.py', 'm2_sparc_data_owner.py', 'm2_sparc_boundaries.py', 'macho_obj.py')}
    inputs = dict(X.INPUTS)
    inputs[T805] = T805_SHA
    rec = dict(plan=806, note=NOTE[2:], summary=summary, inputs=inputs, tools=tools,
               targets=[dict(target='%#x' % rows[t][0], sites=[['%#x' % rows[i][0], '%#x' % rows[j][0]] for i, j in sites[t]], uses=uses[t],
                             rule_s='accepted' if t in S else s_reject.get(t), rule_b='accepted' if t in B else b_reject.get(t),
                             containing_805='%#x' % rows[E805[bisect.bisect_right(E805, t) - 1]][0]) for t in T15],
               literals=[dict(entry='%#x' % rows[t][0], end='%#x' % (c.t0 + 4 * J['ends'][t]),
                              strings=[x.decode('latin1') for x in c.b[c.text['offset'] + 4 * t:c.text['offset'] + 4 * J['ends'][t]].split(b'\0') if x])
                         for t in S],
               containing=[dict(entry='%#x' % rows[e][0], before=J805['out'][e][1], after=J['out'][e][1], end_before='%#x' % (c.t0 + 4 * J805['ends'][e]),
                                end_after='%#x' % (c.t0 + 4 * J['ends'][e])) for e in sorted(containing)],
               incoming_changed=changed_inc)
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    with open(tsv_out, 'w') as f:
        X.write_tsv(f, X.table_rows(c, J, src, kinds), NOTE, cols)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
