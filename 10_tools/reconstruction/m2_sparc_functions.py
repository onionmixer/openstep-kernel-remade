#!/usr/bin/env python3
"""m2_sparc_functions.py -- plan 804 (M2-SPARC-9): SPARC function list and denominator by per-entry reachability.

  python3 10_tools/reconstruction/m2_sparc_functions.py TABLE.tsv RECORD.json

Each plan 797 entry e has the candidate range [e, next entry).  Reachability from e follows SPARC V8 delay slots
(plan 804.2 step 2): annulled branches, ba,a, bn, call/register-call continuation with structure-return metadata
(nonzero unimp) and an unresolved continuation when the slot writes %o7, returns, accepted plan 797 jump tables,
rett, traps as may-return.  "Confirmed" needs (a)-(g) of plan 804.2 step 3.  Validation, removal and exhaustive
insertion tests (step 4) must pass, else nothing is written.  Confirmed means a closed interval under this flow
model and the fixed entry inventory, not an original function proof (plan 804.3).  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, struct, collections, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
from m2_sparc_data_owner import transfer, writes, OPT, EXTRA, P794, P794_OBJ
from m2_sparc_boundaries import ROW

IMG = '03_original/sparc/binaries/mach_kernel'
LISTING = '08_build/artifacts/m2p797/otool/image.txt'
R797 = '09_validation/reconstruction/m2-sparc-boundaries-20261113.json'
M796 = '09_validation/reconstruction/m2-sparc-text-map-20261113.json'
O803 = '06_reconstruction/sparc-objects.tsv'
IDA = '05_ida/exports/sparc/initial-functions.json'
INPUTS = {IMG: '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1',
          LISTING: 'f8a6ce7c6ce4585ac10c8ba63c496fc473bbf306575c5f7f8df62573d057bc68',
          R797: 'a57950676192db8615ae76d18f2379d964f7419831b202801180b055f73cf04c',
          M796: 'be479748f6f7ed3cfea2622949e4539412b66ded64e9118365c77ae2c3e94f85',
          O803: '7aa8214b7a0a25bf64b5b9932215566210ef8dac76b04fc206b6dfc94703ed61',
          IDA: '4072cf4391d0e0e68d6ddf9ec9908e7fbe127d3a10564bb8d21c83503249c205'}
TRAP_TABLE = (0xf0002000, 0xf0003000)
MIN_VALIDATION = 0.90
NOTE = '# plan 804: per-entry reachability; confirmed = closed interval under the plan 804 flow model and the fixed plan 797 entries'
NONCALL = ('fall', 'branch', 'table', 'return', 'slot')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m2_sparc_functions.py) ----
def kind_of(w, is_table_jmp):
    """flow kind of a word: None, call, rcall, ret, tjmp, ijmp, cond, cond,a, ba, ba,a, bn, bn,a, rett, ticc."""
    t = transfer(w)
    if t == 'jmpl':
        if (w >> 25) & 31:
            return 'rcall'
        if (w >> 13) & 1 and (w >> 14) & 31 in (15, 31) and w & 0x1fff in (8, 12):
            return 'ret'
        return 'tjmp' if is_table_jmp else 'ijmp'
    if t is not None:
        return t
    if w >> 30 == 2 and (w >> 19) & 0x3f == 0x39:
        return 'rett'
    if w >> 30 == 2 and (w >> 19) & 0x3f == 0x3a:
        return 'ticc'
    return None


def sx(v, n):
    return (v ^ (1 << (n - 1))) - (1 << (n - 1))


def target_row(w, i, k):
    """row index of a direct call/branch target (relative), else None."""
    if k == 'call':
        return i + sx(w & 0x3fffffff, 30)
    if k in ('cond', 'cond,a', 'ba', 'ba,a', 'bn', 'bn,a'):
        return i + sx(w & 0x3fffff, 22)
    return None


class Code:
    """decoded rows: W words, K kinds, invalid flags, table words per jmp row, struct-return metadata rows."""
    def __init__(self, W, invalid, tables, unimp=None, base=0):
        self.W, self.n, self.base = W, len(W), base
        self.unimp = set(range(len(W))) if unimp is None else set(unimp)
        self.tabjmp = {j: list(ws) for j, ws in tables.items()}
        self.tabword = {w for ws in tables.values() for w in ws}
        self.K = [None if i in self.tabword else kind_of(W[i], i in self.tabjmp) for i in range(self.n)]
        self.invalid = [bool(invalid[i]) or i in self.tabword for i in range(self.n)]
        self.T = [target_row(W[i], i, self.K[i]) if self.K[i] else None for i in range(self.n)]

    def is_meta(self, i):
        return 0 <= i < self.n and i in self.unimp and self.W[i] >> 30 == 0 and (self.W[i] >> 22) & 7 == 0 and self.W[i] & 0x3fffff != 0 \
            and i not in self.tabword


def analyze(code, e, end, entries):
    """reachability of candidate [e, end) with the entry set `entries` (rows).  -> dict."""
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
                flags['call return unresolved'] += 1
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


def verdict(res, e, end, incoming, call_inside, data_inside):
    """(confirmed, reasons) from an analyze() result and the outside evidence for [e, end)."""
    f = collections.Counter(res['flags'])
    if incoming:
        f['incoming edge'] += incoming
    if call_inside:
        f['call into range'] += call_inside
    if data_inside:
        f['data pointer into range'] += data_inside
    return (not f), sorted(f)


def main(tsv_out, json_out):
    for p, h in INPUTS.items():
        assert sha(p) == h, p
    b = open(IMG, 'rb').read()
    img = macho_obj.parse(b)
    text = [s for s in img['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    t0, t1 = text['addr'], text['addr'] + text['size']
    rows = []
    for line in open(LISTING, encoding='latin1').read().split('\n'):
        m = ROW.match(line)
        if m:
            rows.append((int(m.group(1), 16), m.group(2), m.group(3).strip()))
    n = len(rows)
    assert n * 4 == text['size'] and all(rows[i][0] == t0 + 4 * i for i in range(n))
    idx = lambda a: (a - t0) // 4
    W = [struct.unpack('>I', b[text['offset'] + 4 * i:text['offset'] + 4 * i + 4])[0] for i in range(n)]
    r797 = json.load(open(R797))
    tables = {}
    for t in r797['tables']:
        s = idx(int(t['start'], 16))
        tables[idx(int(t['jmp'], 16))] = list(range(s, s + t['words']))
    invalid = [rows[i][1] in ('.long', 'unimp') or W[i] == 0 for i in range(n)]
    code = Code(W, invalid, tables, unimp=[i for i in range(n) if rows[i][1] == 'unimp'], base=t0)
    entries_a = sorted(int(x['address'], 16) for x in r797['entries'])
    assert len(entries_a) == 5077
    ekinds = {int(x['address'], 16): x['kinds'] for x in r797['entries']}
    E = [idx(a) for a in entries_a]
    Eset = set(E)
    ends = {e: (E[k + 1] if k + 1 < len(E) else n) for k, e in enumerate(E)}
    names = collections.defaultdict(list)
    for x in json.load(open(M796))['entries']:
        names[int(x['address'], 16)] = x['names']

    cls = {}
    for e in E:
        if code.invalid[e]:
            cls[e] = 'data name'
        elif TRAP_TABLE[0] <= rows[e][0] < TRAP_TABLE[1]:
            cls[e] = 'trap table'
        else:
            cls[e] = 'function'

    # outside evidence: direct calls and data pointers
    call_t = collections.Counter()
    for i in range(n):
        if code.K[i] == 'call' and 0 <= code.T[i] < n:
            call_t[code.T[i]] += 1
    data_t = collections.Counter()
    for s in img['sections']:
        if s['sectname'] == '__text' or not s['offset'] or not s['size'] or (s['flags'] & 0xff) == 1:
            continue
        d = b[s['offset']:s['offset'] + s['size']]
        for o in range(0, len(d) - 3, 4):
            v = struct.unpack('>I', d[o:o + 4])[0]
            if t0 <= v < t1 and v % 4 == 0:
                data_t[idx(v)] += 1
    call_rows = sorted(call_t)
    data_rows = sorted(data_t)

    def strictly_inside(sorted_rows, counter, e, end):
        lo, hi = bisect.bisect_right(sorted_rows, e), bisect.bisect_left(sorted_rows, end)
        return sum(counter[r] for r in sorted_rows[lo:hi])

    # all candidates
    res = {e: analyze(code, e, ends[e], Eset) for e in E if cls[e] != 'data name'}
    dest = []
    for e, r in res.items():
        for frm, j, how in r['edges']:
            if how in NONCALL and 0 <= j < n and not (e <= j < ends[e]):
                dest.append((j, e))
    dest.sort()
    dkeys = [d for d, _ in dest]

    def incoming(e, end, exclude):
        lo, hi = bisect.bisect_left(dkeys, e), bisect.bisect_left(dkeys, end)
        return sum(1 for d, src in dest[lo:hi] if src not in exclude)

    out = {}
    for e, r in res.items():
        ok, why = verdict(r, e, ends[e], incoming(e, ends[e], {e}), strictly_inside(call_rows, call_t, e, ends[e]),
                          strictly_inside(data_rows, data_t, e, ends[e]))
        out[e] = (ok, why)
    confirmed = {e for e, (ok, _) in out.items() if ok}

    # validation objects (as plan 797)
    osym = collections.defaultdict(list)
    for y in img['symbols']:
        if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == text['index']:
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
            e = idx(a)
            assert e in Eset, hex(a)
            c = e in confirmed
            same = ends[e] == idx(z)
            vfun.append(dict(object=name, start='%#x' % a, end='%#x' % z, confirmed=c, same_range=same))
            if c and not same:
                vwrong.append(vfun[-1])
    vconf = sum(1 for v in vfun if v['confirmed'])

    # removal test
    rem_fail, rem_n = [], 0
    for k in range(1, len(E)):
        f, g = E[k - 1], E[k]
        if f not in confirmed:
            continue
        rem_n += 1
        end2 = E[k + 1] if k + 1 < len(E) else n
        ents2 = Eset - {g}
        r = analyze(code, f, end2, ents2)
        ok, _ = verdict(r, f, end2, incoming(f, end2, {f, g}), strictly_inside(call_rows, call_t, f, end2),
                        strictly_inside(data_rows, data_t, f, end2))
        if ok:
            rem_fail.append('%#x' % rows[g][0])

    # insertion test (exhaustive, local)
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
            okf, _ = verdict(fr, e, r_, base_in + into_front, strictly_inside(call_rows, call_t, e, r_),
                             strictly_inside(data_rows, data_t, e, r_))
            okb, _ = verdict(bk, r_, end, into_back, strictly_inside(call_rows, call_t, r_, end),
                             strictly_inside(data_rows, data_t, r_, end))
            if okf or okb:
                ins_fail.append(('%#x' % rows[e][0], '%#x' % rows[r_][0], okf, okb))

    passed = not vwrong and not rem_fail and not ins_fail and vconf >= MIN_VALIDATION * len(vfun)
    if not passed:
        print(json.dumps(dict(validation_wrong=vwrong[:10], validation_confirmed=vconf, validation=len(vfun),
                              removal_fail=rem_fail[:10], removal=rem_n, insertion_fail=ins_fail[:10], insertion=ins_n), indent=1))
        sys.exit('plan 804: tests failed; nothing written')

    # objects (plan 803) and IDA
    orows = [r for r in csv.DictReader((l for l in open(O803) if not l.startswith('#')), delimiter='\t') if r['row']]
    ostart = [int(r['start_upper'], 16) for r in orows]

    def row_of(a):
        k = bisect.bisect_right(ostart, a) - 1
        r = orows[k]
        return r['id'] if a < int(r['end_lower'], 16) else 'window-after-' + r['id']
    ida = [(int(f['start'], 16), int(f['end'], 16)) for f in json.load(open(IDA))]
    conf_rng = {rows[e][0]: rows[ends[e] - 1][0] + 4 if ends[e] <= n else t1 for e in confirmed}
    ida_both = sum(1 for s, z in ida if conf_rng.get(s) == z)
    ida_start = sum(1 for s, z in ida if s in conf_rng and conf_rng[s] != z)
    ida_set = {s for s, _ in ida}
    reasons = collections.Counter(w for e, (ok, why) in out.items() if not ok and cls[e] == 'function' for w in why)
    fn = [e for e in E if cls[e] == 'function']
    cb = sum(4 * (ends[e] - e) for e in fn if e in confirmed)
    oth = collections.Counter('trap table' if rows[i][0] < TRAP_TABLE[1] else 'outside trap table' for i in range(n) if code.K[i] == 'ijmp')
    anomalies = dict(
        data_like_function_entries=['%#x %s' % (rows[e][0], ','.join(names.get(rows[e][0], []))) for e in fn
                                    if any(nm.endswith('Prototype') for nm in names.get(rows[e][0], []))],
        data_pointer_non_entry=sorted('%#x' % rows[r][0] for r in data_t if r not in Eset))
    summary = dict(entries=len(E), functions=len(fn), data_names=sum(1 for e in E if cls[e] == 'data name'),
                   trap_table=sum(1 for e in E if cls[e] == 'trap table'),
                   confirmed=sum(1 for e in fn if e in confirmed), confirmed_bytes=cb,
                   confirmed_percent=round(100 * cb / (t1 - t0), 2), unconfirmed=sum(1 for e in fn if e not in confirmed),
                   reasons=dict(reasons), validation=len(vfun), validation_confirmed=vconf, validation_wrong=len(vwrong),
                   removal=rem_n, removal_fail=len(rem_fail), insertion=ins_n, insertion_fail=len(ins_fail),
                   indirect_jumps=dict(oth), ida=dict(functions=len(ida), same_range=ida_both, same_start_only=ida_start,
                                                      confirmed_without_ida=sum(1 for s in conf_rng if s not in ida_set),
                                                      ida_start_not_entry=sum(1 for s in ida_set if idx(s) not in Eset)),
                   anomalies=dict((k, len(v)) for k, v in anomalies.items()))
    tools = {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), x)): sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), x))
             for x in ('m2_sparc_functions.py', 'm2_sparc_data_owner.py', 'm2_sparc_boundaries.py', 'macho_obj.py')}
    table = []
    for e in E:
        a = rows[e][0]
        ok, why = out.get(e, (None, []))
        table.append(dict(entry='%#x' % a, end='%#x' % (t0 + 4 * ends[e]), rows=ends[e] - e, names=','.join(names.get(a, [])),
                          kinds='+'.join(ekinds[a]), cls=cls[e], verdict='' if cls[e] == 'data name' else ('confirmed' if ok else 'unconfirmed'),
                          reasons=';'.join(why), object_row=row_of(a)))
    rec = dict(plan=804, note=NOTE[2:], summary=summary, inputs=dict(INPUTS), tools=tools, validation=vfun,
               removal_fail=rem_fail, insertion_fail=ins_fail, anomalies=anomalies)
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    with open(tsv_out, 'w') as f:
        f.write(NOTE + '\n')
        w = csv.DictWriter(f, fieldnames=list(table[0]), delimiter='\t', lineterminator='\n')
        w.writeheader()
        for x in table:
            w.writerow(x)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
