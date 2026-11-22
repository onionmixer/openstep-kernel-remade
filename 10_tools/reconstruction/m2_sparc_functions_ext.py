#!/usr/bin/env python3
"""m2_sparc_functions_ext.py -- plan 805 (M2-SPARC-10): data-pointer entries (rule A) added to the plan 797 entries,
and the plan 804 function judgement and tests run again.

  python3 10_tools/reconstruction/m2_sparc_functions_ext.py TABLE.tsv RECORD.json

Rule A (plan 805.2 step 1): a row pointed by an aligned word of a file-backed non-zero-fill section outside __text,
not a plan 797 entry, an instruction row, after a flow end, not a non-call direct branch target, not a possibly
executed delay slot and not a call continuation.  The plan 804 pure parts are imported unchanged; the pipeline is
run first without A and must reproduce the plan 804 table byte for byte.  Confirmed means a closed interval under
the plan 804 flow model and the entries plan 797 + A (plan 805.3).  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, struct, collections, bisect, io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m2_sparc_functions as F4
from m2_sparc_functions import Code, analyze, verdict, NONCALL, TRAP_TABLE, MIN_VALIDATION, IMG, LISTING, R797, M796, O803, IDA
from m2_sparc_data_owner import OPT, EXTRA, P794, P794_OBJ, scan, transfer, slot_start_allowed
from m2_sparc_boundaries import ROW

T804 = '06_reconstruction/sparc-functions.tsv'
R804 = '09_validation/reconstruction/m2-sparc-functions-20261113.json'
INPUTS = dict(F4.INPUTS)
INPUTS.update({T804: '8efcfd50894242e542360706eb9262ffc61fe3f1c0124d63b189189dfa6d83ef',
               R804: '9ac9b94336ee3a2c229a2e57908f2b5ba40cb47d49a814b57bffb44c667c2b14'})
NOTE = '# plan 805: plan 804 judgement with the entries plan 797 + rule A (data-pointer entries); confirmed = closed under that model'
UNCOND = ('ba', 'ret', 'rett', 'ijmp', 'tjmp')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m2_sparc_functions_ext.py) ----
def rule_a_failures(i, entries, invalid, pointed, K, tab_last, branch_targets, slots, conts):
    """failed conditions (1)-(6) of rule A for row i."""
    f = []
    if i not in pointed:
        f.append(1)
    if i in entries:
        f.append(2)
    if invalid[i]:
        f.append(3)
    p, q = i - 1, i - 2
    end_before = (p >= 0 and (K[p] == 'ba,a' or p in tab_last or invalid[p])) or (q >= 0 and K[q] in UNCOND and not invalid[q])
    if not end_before:
        f.append(4)
    if i in branch_targets:
        f.append(5)
    if i in slots or i in conts:
        f.append(6)
    return f


def flow_sets(code, unimp):
    """(non-call direct branch targets, possibly executed slot rows, call continuation rows)."""
    bt, slots, conts = set(), set(), set()
    for i in range(code.n):
        k = code.K[i]
        if k is None:
            continue
        if k not in ('ba,a', 'bn,a', 'ticc'):
            slots.add(i + 1)
        if k not in ('call', 'rcall') and code.T[i] is not None:
            bt.add(code.T[i])
        if k in ('call', 'rcall'):
            c = i + 2
            if c in unimp and code.W[c] & 0x3fffff:
                c += 1
            conts.add(c)
    return bt, slots, conts


class Ctx:
    pass


def load():
    for p, h in INPUTS.items():
        assert sha(p) == h, p
    c = Ctx()
    b = open(IMG, 'rb').read()
    img = macho_obj.parse(b)
    text = [s for s in img['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    c.b, c.img, c.text = b, img, text
    c.t0, c.t1 = text['addr'], text['addr'] + text['size']
    rows = []
    for line in open(LISTING, encoding='latin1').read().split('\n'):
        m = ROW.match(line)
        if m:
            rows.append((int(m.group(1), 16), m.group(2), m.group(3).strip()))
    n = len(rows)
    assert n * 4 == text['size'] and all(rows[i][0] == c.t0 + 4 * i for i in range(n))
    c.rows, c.n = rows, n
    c.idx = lambda a: (a - c.t0) // 4
    W = [struct.unpack('>I', b[text['offset'] + 4 * i:text['offset'] + 4 * i + 4])[0] for i in range(n)]
    c.r797 = json.load(open(R797))
    tables = {}
    for t in c.r797['tables']:
        s = c.idx(int(t['start'], 16))
        tables[c.idx(int(t['jmp'], 16))] = list(range(s, s + t['words']))
    c.tab_last = {ws[-1] for ws in tables.values()}
    invalid = [rows[i][1] in ('.long', 'unimp') or W[i] == 0 for i in range(n)]
    c.unimp = {i for i in range(n) if rows[i][1] == 'unimp'}
    c.code = Code(W, invalid, tables, unimp=sorted(c.unimp), base=c.t0)
    c.E797 = [c.idx(int(x['address'], 16)) for x in c.r797['entries']]
    assert c.E797 == sorted(c.E797) and len(c.E797) == 5077
    c.ekinds = {int(x['address'], 16): x['kinds'] for x in c.r797['entries']}
    c.names = collections.defaultdict(list)
    for x in json.load(open(M796))['entries']:
        c.names[int(x['address'], 16)] = x['names']
    call_t = collections.Counter()
    for i in range(n):
        if c.code.K[i] == 'call' and 0 <= c.code.T[i] < n:
            call_t[c.code.T[i]] += 1
    data_t = collections.Counter()
    c.pointing = collections.defaultdict(list)
    for s in img['sections']:
        if s['sectname'] == '__text' or not s['offset'] or not s['size'] or (s['flags'] & 0xff) == 1:
            continue
        d = b[s['offset']:s['offset'] + s['size']]
        for o in range(0, len(d) - 3, 4):
            v = struct.unpack('>I', d[o:o + 4])[0]
            if c.t0 <= v < c.t1 and v % 4 == 0:
                data_t[c.idx(v)] += 1
                c.pointing[c.idx(v)].append('%s %#x' % (s['sectname'], s['addr'] + o))
    c.call_t, c.data_t = call_t, data_t
    c.call_rows, c.data_rows = sorted(call_t), sorted(data_t)
    return c


def strictly_inside(sorted_rows, counter, e, end):
    lo, hi = bisect.bisect_right(sorted_rows, e), bisect.bisect_left(sorted_rows, end)
    return sum(counter[r] for r in sorted_rows[lo:hi])


def judge(c, E, literal=frozenset()):
    """plan 804 judgement and tests for the sorted entry list E; entries in `literal` are text literals (plan 806),
    not function candidates.  -> dict."""
    code, n, rows = c.code, c.n, c.rows
    Eset = set(E)
    ends = {e: (E[k + 1] if k + 1 < len(E) else n) for k, e in enumerate(E)}
    cls = {e: 'text literal' if e in literal else 'data name' if code.invalid[e] else 'trap table' if TRAP_TABLE[0] <= rows[e][0] < TRAP_TABLE[1]
           else 'function' for e in E}
    res = {e: analyze(code, e, ends[e], Eset) for e in E if cls[e] not in ('data name', 'text literal')}
    dest = sorted((j, e) for e, r in res.items() for _, j, how in r['edges'] if how in NONCALL and 0 <= j < n and not e <= j < ends[e])
    dkeys = [d for d, _ in dest]

    def incoming(e, end, exclude):
        lo, hi = bisect.bisect_left(dkeys, e), bisect.bisect_left(dkeys, end)
        return sum(1 for d, src in dest[lo:hi] if src not in exclude)
    out, inc = {}, {}
    for e, r in res.items():
        inc[e] = incoming(e, ends[e], {e})
        out[e] = verdict(r, e, ends[e], inc[e], strictly_inside(c.call_rows, c.call_t, e, ends[e]),
                         strictly_inside(c.data_rows, c.data_t, e, ends[e]))
    confirmed = {e for e, (ok, _) in out.items() if ok}
    # validation
    osym = collections.defaultdict(list)
    for y in c.img['symbols']:
        if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == c.text['index']:
            osym[y['name']].append(y['value'])
    opt = json.load(open(OPT))
    vobjs = [(o['object'], o['variant'], o['obj'], o['obj_sha256']) for o in opt['objects']
             if (o['variant'] == 'V2' and o['verdict'] == 'OBJECT_MATCH') or ((o['object'], o['variant']) in EXTRA and o['verdict'] == 'OBJECT_MATCH')]
    p794 = json.load(open(P794))['objects']['inl_V2']
    assert p794['verdict'] == 'OBJECT_MATCH'
    vobjs.append(('x86-vfs_dnlc', 'inl_V2', P794_OBJ, p794['sha256']))
    vfun, vwrong = [], []
    for name, var, path, osha in vobjs:
        ob_b = open(path, 'rb').read()
        assert hashlib.sha256(ob_b).hexdigest() == osha, path
        ob = macho_obj.parse(ob_b)
        ot = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
        fs = [y for y in ob['symbols'] if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        ds = {a - y['value'] for y in fs if y['ext'] for a in osym[y['name']]}
        assert len(ds) == 1, name
        dl = ds.pop()
        st = sorted({y['value'] for y in fs})
        for k, v in enumerate(st):
            a, z = v + dl, (st[k + 1] if k + 1 < len(st) else ot['addr'] + ot['size']) + dl
            e = c.idx(a)
            assert e in Eset, hex(a)
            ok = e in confirmed
            vfun.append(dict(object=name, start='%#x' % a, end='%#x' % z, confirmed=ok, same_range=ends[e] == c.idx(z)))
            if ok and ends[e] != c.idx(z):
                vwrong.append(vfun[-1])
    vconf = sum(1 for v in vfun if v['confirmed'])
    rem_fail, rem_n = [], 0
    for k in range(1, len(E)):
        f, g = E[k - 1], E[k]
        if f not in confirmed:
            continue
        rem_n += 1
        end2 = E[k + 1] if k + 1 < len(E) else n
        r = analyze(code, f, end2, Eset - {g})
        if verdict(r, f, end2, incoming(f, end2, {f, g}), strictly_inside(c.call_rows, c.call_t, f, end2),
                   strictly_inside(c.data_rows, c.data_t, f, end2))[0]:
            rem_fail.append('%#x' % rows[g][0])
    ins_fail, ins_n = [], 0
    for e in sorted(confirmed):
        end = ends[e]
        base_in = incoming(e, end, {e})
        for r_ in range(e + 1, end):
            ins_n += 1
            ents2 = Eset | {r_}
            fr, bk = analyze(code, e, r_, ents2), analyze(code, r_, end, ents2)
            into_back = sum(1 for _, j, how in fr['edges'] if how in NONCALL and r_ <= j < end)
            into_front = sum(1 for _, j, how in bk['edges'] if how in NONCALL and e <= j < r_)
            okf = verdict(fr, e, r_, base_in + into_front, strictly_inside(c.call_rows, c.call_t, e, r_),
                          strictly_inside(c.data_rows, c.data_t, e, r_))[0]
            okb = verdict(bk, r_, end, into_back, strictly_inside(c.call_rows, c.call_t, r_, end),
                          strictly_inside(c.data_rows, c.data_t, r_, end))[0]
            if okf or okb:
                ins_fail.append(('%#x' % rows[e][0], '%#x' % rows[r_][0], okf, okb))
    passed = not vwrong and not rem_fail and not ins_fail and vconf >= MIN_VALIDATION * len(vfun)
    return dict(E=E, ends=ends, cls=cls, out=out, inc=inc, confirmed=confirmed, vfun=vfun, vwrong=vwrong, vconf=vconf, dest=dest,
                rem_n=rem_n, rem_fail=rem_fail, ins_n=ins_n, ins_fail=ins_fail, passed=passed)


def table_rows(c, J, source, kinds_of=None):
    orows = [r for r in csv.DictReader((l for l in open(O803) if not l.startswith('#')), delimiter='\t') if r['row']]
    ostart = [int(r['start_upper'], 16) for r in orows]

    def row_of(a):
        k = bisect.bisect_right(ostart, a) - 1
        r = orows[k]
        return r['id'] if a < int(r['end_lower'], 16) else 'window-after-' + r['id']
    out = []
    for e in J['E']:
        a = c.rows[e][0]
        ok, why = J['out'].get(e, (None, []))
        kinds = '+'.join(c.ekinds[a]) if a in c.ekinds else (kinds_of(e) if kinds_of else 'data_pointer')
        out.append(dict(entry='%#x' % a, end='%#x' % (c.t0 + 4 * J['ends'][e]), rows=J['ends'][e] - e, names=','.join(c.names.get(a, [])),
                        kinds=kinds, cls=J['cls'][e], verdict='' if J['cls'][e] in ('data name', 'text literal') else ('confirmed' if ok else 'unconfirmed'),
                        reasons=';'.join(why), object_row=row_of(a), entry_source=source(e)))
    return out


def write_tsv(f, rows, note, cols):
    f.write(note + '\n')
    w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    for x in rows:
        w.writerow(x)


def main(tsv_out, json_out):
    c = load()
    code = c.code
    # 0. reproduction of plan 804 without A
    J0 = judge(c, c.E797)
    assert J0['passed']
    cols804 = ['entry', 'end', 'rows', 'names', 'kinds', 'cls', 'verdict', 'reasons', 'object_row']
    buf = io.StringIO()
    write_tsv(buf, table_rows(c, J0, lambda e: '797'), F4.NOTE, cols804)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == INPUTS[T804], 'plan 804 table not reproduced'

    # 1. rule A
    Eset0 = set(c.E797)
    bt, slots, conts = flow_sets(code, c.unimp)
    pointed = set(c.data_t)
    cand = sorted(r for r in pointed if r not in Eset0)
    A, rejected = [], {}
    for i in cand:
        f = rule_a_failures(i, Eset0, code.invalid, pointed, code.K, c.tab_last, bt, slots, conts)
        if f:
            rejected[i] = f
        else:
            A.append(i)
    # 2. judgement with A
    E1 = sorted(Eset0 | set(A))
    J1 = judge(c, E1)
    if not J1['passed']:
        print(json.dumps(dict(validation_wrong=J1['vwrong'][:10], validation_confirmed=J1['vconf'], removal_fail=J1['rem_fail'][:10],
                              insertion_fail=J1['ins_fail'][:10]), indent=1))
        sys.exit('plan 805: tests failed; nothing written')
    # 3. assertions
    k1 = bisect.bisect_right
    containing = {c.E797[k1(c.E797, a) - 1] for a in A}
    for e in J0['confirmed']:
        assert e in J1['confirmed'] and J0['ends'][e] == J1['ends'][e], hex(c.rows[e][0])
    changed_inc = []
    for e in c.E797:
        if e in containing:
            continue
        assert J0['ends'][e] == J1['ends'][e] and J0['out'].get(e) == J1['out'].get(e), hex(c.rows[e][0])
        if e in J0['inc'] and J0['inc'][e] != J1['inc'][e]:
            changed_inc.append(['%#x' % c.rows[e][0], J0['inc'][e], J1['inc'][e]])

    # 4. observation: strict code pointers
    tabset = code.tabword
    unconf = {c.idx(int(a, 16)) for a in c.r797['unconfirmed_rows']}
    W = code.W
    ok_start = lambda i: i not in tabset and i not in unconf and (i == 0 or transfer(W[i - 1]) is None or slot_start_allowed(transfer(W[i - 1])))
    refs = scan(W, ok_start, lambda j: j in tabset or j in Eset0 or j in unconf)
    tstart = {c.idx(int(t['start'], 16)) for t in c.r797['tables']}
    rstart = {c.idx(int(t['start'], 16)) for t in c.r797['summary']['rejected_tables']}
    cp = collections.defaultdict(list)
    for i, j, v, kk in refs:
        if c.t0 <= v < c.t1 and v % 4 == 0 and kk == 'addr' and c.idx(v) not in Eset0:
            cp[c.idx(v)].append(['%#x' % c.rows[i][0], '%#x' % c.rows[j][0]])
    cpc = collections.Counter('accepted table start' if r in tstart else 'rejected table start' if r in rstart else 'other' for r in cp)
    ida = [int(f['start'], 16) for f in json.load(open(IDA))]
    ida_only = {('%#x' % a): cp.get(c.idx(a), []) for a in ida if c.idx(a) not in Eset0}

    # outputs
    fn1 = [e for e in E1 if J1['cls'][e] == 'function']
    cb = sum(4 * (J1['ends'][e] - e) for e in fn1 if e in J1['confirmed'])
    newc = [e for e in J1['confirmed'] if e not in J0['confirmed']]
    summary = dict(entries=len(E1), entries_797=len(c.E797), rule_a=len(A), rule_a_rejected=len(rejected),
                   rule_a_candidates=len(cand), containing_candidates=len(containing),
                   functions=len(fn1), confirmed=sum(1 for e in fn1 if e in J1['confirmed']), confirmed_bytes=cb,
                   confirmed_percent=round(100 * cb / (c.t1 - c.t0), 2), unconfirmed=sum(1 for e in fn1 if e not in J1['confirmed']),
                   newly_confirmed=len(newc), newly_confirmed_797=sum(1 for e in newc if e in Eset0), newly_confirmed_a=sum(1 for e in newc if e not in Eset0),
                   a_confirmed=sum(1 for e in A if e in J1['confirmed']),
                   reasons=dict(collections.Counter(w for e, (ok, why) in J1['out'].items() if not ok and J1['cls'][e] == 'function' for w in why)),
                   validation=len(J1['vfun']), validation_confirmed=J1['vconf'], validation_wrong=len(J1['vwrong']),
                   removal=J1['rem_n'], removal_fail=len(J1['rem_fail']), insertion=J1['ins_n'], insertion_fail=len(J1['ins_fail']),
                   reproduced_804=True, incoming_changed_elsewhere=len(changed_inc), code_pointer_targets=dict(cpc))
    tools = {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), x)): sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), x))
             for x in ('m2_sparc_functions_ext.py', 'm2_sparc_functions.py', 'm2_sparc_data_owner.py', 'm2_sparc_boundaries.py', 'macho_obj.py')}
    rec = dict(plan=805, note=NOTE[2:], summary=summary, inputs=dict(INPUTS), tools=tools,
               rule_a=[dict(entry='%#x' % c.rows[i][0], pointed_by=c.pointing[i], containing_797='%#x' % c.rows[c.E797[k1(c.E797, i) - 1]][0],
                            verdict='confirmed' if i in J1['confirmed'] else 'unconfirmed', reasons=J1['out'][i][1]) for i in A],
               rule_a_rejected={('%#x' % c.rows[i][0]): f for i, f in rejected.items()},
               containing=[dict(entry='%#x' % c.rows[e][0], before=J0['out'][e][1], after=J1['out'][e][1], end_before='%#x' % (c.t0 + 4 * J0['ends'][e]),
                                end_after='%#x' % (c.t0 + 4 * J1['ends'][e])) for e in sorted(containing)],
               incoming_changed=changed_inc, code_pointers={('%#x' % c.rows[r][0]): v for r, v in sorted(cp.items())
                                                             if r not in tstart and r not in rstart},
               ida_only=ida_only)
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    with open(tsv_out, 'w') as f:
        write_tsv(f, table_rows(c, J1, lambda e: '797' if e in Eset0 else 'A'), NOTE, cols804 + ['entry_source'])
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
