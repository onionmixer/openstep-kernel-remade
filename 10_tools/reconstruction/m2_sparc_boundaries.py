#!/usr/bin/env python3
"""m2_sparc_boundaries.py -- plan 797 (M2-SPARC-2): boundaries between the plan 796 candidate runs of the
SPARC original's __TEXT,__text, by assigning unnamed functions (statics) to owners.

  python3 10_tools/reconstruction/m2_sparc_boundaries.py BOUNDARIES.tsv RECORD.json

Listing: real-machine otool -arch sparc -tv (plan 797.1).  Every row is decoded from the image bytes as well;
call/sethi/branch fields must agree with the listing.  Jump tables are accepted only with their dispatch
(jmp %reg; nop; ld [idx+base]; sll; base = sethi/or table start; guard cmp idx,K + bgu/bgu,a; K+1 = length).
Reachability follows SPARC V8 delay-slot semantics from symbols, ObjC IMPs, and the call/branch/table targets of
reached rows; a `save %sp,...` row that is not reached and follows a flow end becomes an unnamed entry (fixed
point).  Unreached non-table rows are unconfirmed code.  Ownership: plan 796 keys seed the named entries; an
unnamed function takes every owner that reaches it through code references via unnamed functions only (reverse
search); a caller-less unnamed function on the way contributes "none" (plan 416 semantics).  A boundary between
plan 796 runs A and B is decided only when every unnamed entry in the window is owned by A or B, A's first, and
the window holds no unconfirmed entry/code, rejected table candidate or out-of-table .long row.
Validation: L1 OBJECT_MATCH objects placed in the original (plan 797.2 step 9).  Read-only apart from outputs.
"""
import sys, os, re, json, csv, hashlib, collections, struct, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R

IMG = '03_original/sparc/binaries/mach_kernel'
IMG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
LISTING = '08_build/artifacts/m2p797/otool/image.txt'
LISTING_SHA = 'f8a6ce7c6ce4585ac10c8ba63c496fc473bbf306575c5f7f8df62573d057bc68'
SYMS = '03_original/sparc/inventory/symbols.tsv'
MAP = '09_validation/reconstruction/m2-sparc-text-map-20261113.json'
OPT = '09_validation/reconstruction/m0-sparc-opt-20261112.json'
P794 = '09_validation/reconstruction/m0-sparc-vfsdnlc-p794-20261112.json'
P794_OBJ = '08_build/runs/m0p794-d1/out/inl_V2__vfs_dnlc.o'
EXTRA = [('x86-label_subr', 'V0')]          # plan 797.2 step 9: D183 DriverKit form
NOTE = '# plan 797: rule-based boundaries between plan 796 candidate runs; not content equality, not SPARC sources'
ROW = re.compile(r'^([0-9a-f]{8})\t(\S*)\t?(.*)$')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def sx(v, n):
    return (v ^ (1 << (n - 1))) - (1 << (n - 1))


def dest(op):
    return op.split(',')[-1].strip() if op else None


def main(out_tsv, out_json):
    b = open(IMG, 'rb').read()
    assert hashlib.sha256(b).hexdigest() == IMG_SHA
    assert sha(LISTING) == LISTING_SHA
    img = macho_obj.parse(b)
    T = [s for s in img['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    t0, t1 = T['addr'], T['addr'] + T['size']
    word = lambda a: struct.unpack('>I', b[T['offset'] + a - t0:T['offset'] + a - t0 + 4])[0]
    intext = lambda v: t0 <= v < t1

    # 1. listing
    rows, labels = [], {}
    pend = None
    for line in open(LISTING, encoding='latin1').read().split('\n'):
        m = ROW.match(line)
        if m:
            a = int(m.group(1), 16)
            rows.append((a, m.group(2), m.group(3).strip()))
            if pend is not None:
                labels[a] = pend
                pend = None
        elif line.endswith(':') and not line.startswith('/'):
            pend = line[:-1]
    n = len(rows)
    assert n * 4 == T['size'] and rows[0][0] == t0 and all(rows[i][0] == t0 + 4 * i for i in range(n))
    idx = lambda a: (a - t0) // 4
    syms = collections.defaultdict(list)
    for r in csv.DictReader(open(SYMS), delimiter='\t'):
        if r['debug'] == '0' and r['section'] == str(T['index']):
            syms[int(r['value'], 16)].append(r['name'])
    assert set(labels) == set(syms) and all(labels[a] in syms[a] for a in labels)

    W = [word(a) for a, _, _ in rows]
    # decode
    kind, tgt, annul, cond_always = [None] * n, [None] * n, [False] * n, [False] * n
    agree = collections.Counter()
    for i, (a, mn, op) in enumerate(rows):
        w = W[i]
        o = w >> 30
        if o == 1:
            kind[i], tgt[i] = 'call', (a + (sx(w & 0x3fffffff, 30) << 2)) & 0xffffffff
            assert mn == 'call' and int(op, 16) == tgt[i], (hex(a), mn, op)
            agree['call'] += 1
        elif o == 0 and (w >> 22) & 7 in (2, 6, 7):
            c = (w >> 25) & 0xf
            kind[i], tgt[i], annul[i] = 'branch', (a + (sx(w & 0x3fffff, 22) << 2)) & 0xffffffff, bool((w >> 29) & 1)
            cond_always[i] = c == 8
            if c == 0:
                kind[i] = 'never'          # bn: not a transfer (slot annulled iff a=1)
            assert op.split(',')[0].strip().startswith('0x') and int(op.split(',')[0], 16) == tgt[i], (hex(a), mn, op)
            agree['branch'] += 1
        elif o == 0 and (w >> 22) & 7 == 4:
            if w == 0x01000000 and mn == 'nop':
                agree['nop'] += 1
            else:
                assert mn == 'sethi' and int(op.split(',')[0], 16) == (w & 0x3fffff) << 10, (hex(a), mn, op)
                agree['sethi'] += 1
        elif o == 2 and (w >> 19) & 0x3f == 0x38:
            kind[i] = 'jmpl_call' if (w >> 25) & 31 else 'jmpl'
        elif o == 2 and (w >> 19) & 0x3f == 0x39:
            kind[i] = 'rett'

    # 2. jump tables
    def writes(i, reg):
        return kind[i] is None and rows[i][1] not in ('cmp', 'btst', 'tst', 'st', 'stb', 'sth', 'std', 'nop') \
            and not rows[i][1].startswith('st') and dest(rows[i][2]) == reg

    tables, rejected, tabword = [], [], {}
    for k in range(n - 2):
        a, mn, op = rows[k]
        if not (kind[k] == 'jmpl' and mn == 'jmp' and re.match(r'^%[goli]\d$', op)):
            continue
        j = k + 2
        run = []
        while j < n and intext(W[j]):
            run.append(j)
            j += 1
        if not run:
            continue
        why = None
        jreg = op
        if rows[k + 1][1] != 'nop':
            why = 'slot not nop'
        li = next((i for i in range(k - 1, max(k - 9, -1), -1)
                   if rows[i][1] == 'ld' and re.match(r'^\[%\w+\+%\w+\],' + re.escape(jreg) + '$', rows[i][2])), None)
        if why is None and li is None:
            why = 'no ld'
        if why is None:
            r1, r2 = re.match(r'^\[(%\w+)\+(%\w+)\],', rows[li][2]).groups()
            sl = None
            for i in range(li - 1, max(li - 7, -1), -1):
                m = re.match(r'^(%\w+),0x2,(%\w+)$', rows[i][2])
                if rows[i][1] == 'sll' and m and m.group(2) in (r1, r2):
                    sl = (i, m.group(1), m.group(2))
                    break
            if sl is None:
                for i in range(li - 1, max(li - 61, -1), -1):
                    m = re.match(r'^(%\w+),0x2,(%\w+)$', rows[i][2])
                    if rows[i][1] == 'sll' and m and m.group(2) in (r1, r2):
                        sl = (i, m.group(1), m.group(2))
                        break
            if sl is None:
                why = 'no sll'
        if why is None:
            base = r2 if sl[2] == r1 else r1
            bi = next((i for i in range(li - 1, max(li - 61, -1), -1) if writes(i, base)), None)
            bv = None
            if bi is not None:
                m = re.match(r'^(0x[0-9a-f]+),(%\w+),' + re.escape(base) + '$', rows[bi][2])
                if rows[bi][1] in ('or', 'add') and m:
                    hreg = m.group(2)
                    hi = next((i for i in range(bi - 1, max(bi - 41, -1), -1) if writes(i, hreg) or rows[i][1] == 'sethi'
                               and dest(rows[i][2]) == hreg), None)
                    if hi is not None and rows[hi][1] == 'sethi':
                        bv = int(rows[hi][2].split(',')[0], 16) + int(m.group(1), 16)
            if bv != rows[run[0]][0]:
                why = 'base %s' % (hex(bv) if bv is not None else None)
        if why is None:
            gi = next((i for i in range(sl[0] - 1, max(sl[0] - 13, -1), -1) if rows[i][1] in ('bgu', 'bgu,a')), None)
            K = None
            if gi is not None:
                for c in range(gi - 1, max(gi - 13, -1), -1):
                    m = re.match(r'^(%\w+),(0x[0-9a-f]+|\d+)$', rows[c][2])
                    if rows[c][1] == 'cmp' and m and m.group(1) == sl[1]:
                        # no write to the index between cmp and sll, except in the annulled slot of the bgu,a guard
                        if not any(writes(x, sl[1]) for x in range(c + 1, sl[0])
                                   if not (rows[gi][1] == 'bgu,a' and x == gi + 1)):
                            K = int(m.group(2), 0)
                        break
            if K is None:
                why = 'no guard'
            elif K + 1 != len(run):
                why = 'guard %d length %d' % (K, len(run))
        if why is None:
            vals = [W[j] for j in run]
            if any(v % 4 for v in vals):
                why = 'unaligned value'
        if why is None:
            tables.append(dict(jmp=k, words=run))
            for j in run:
                tabword[j] = k
        else:
            rejected.append(dict(jmp='0x%x' % a, why=why, words=len(run), start='0x%x' % rows[run[0]][0]))
    tabset = set(tabword)
    for t in tables:
        assert not any(idx(W[j]) in tabset for j in t['words'])
    longrows = {i for i in range(n) if rows[i][1] == '.long' and i not in tabset}
    rejwords = set()
    for r in rejected:
        s = idx(int(r['start'], 16))
        rejwords.update(range(s, s + r['words']))

    # §796 seeds
    mp = json.load(open(MAP))
    E796 = mp['entries']
    tok, runs796, ri = {}, [], -1
    prev = object()
    for e in E796:
        if e['key'] != prev:
            ri += 1
            runs796.append(dict(index=ri, key=e['key'], entries=[]))
            prev = e['key']
        a = int(e['address'], 16)
        runs796[-1]['entries'].append(a)
        tok[a] = e['key'] if e['key'] is not None else ('unmapped', ri)
    assert len(runs796) == mp['summary']['runs']
    imps = {int(e['address'], 16) for e in E796 if e['kind'] == 'imp'}
    named = set(syms) | imps
    assert set(tok) == named

    # 3./4. reachability with unnamed save entries (fixed point)
    def is_flow_end_before(i):
        if i < 1:
            return False
        p = i - 1
        if p in tabset:
            return tabword.get(p) is not None and p == tables_last.get(tabword[p])
        if kind[p] == 'branch' and cond_always[p] and annul[p]:
            return True                       # b,a
        q = i - 2
        if q >= 0 and q not in tabset and (kind[q] in ('jmpl', 'rett') or (kind[q] == 'branch' and cond_always[q] and not annul[q])):
            return True                       # slot of an unconditional transfer
        return False
    tables_last = {t['jmp']: t['words'][-1] for t in tables}

    def closure(seeds):
        normal, slot = set(), set()
        todo = [s for s in seeds]
        calls_from = set()
        while todo:
            i = todo.pop()
            if i in normal or i in tabset or not 0 <= i < n:
                continue
            normal.add(i)
            k = kind[i]
            nxt = []
            if k is None:
                nxt.append(i + 1)
            elif k == 'never':
                if annul[i]:
                    nxt.append(i + 2)
                else:
                    nxt.append(i + 1)
            else:
                if not (k == 'branch' and cond_always[i] and annul[i]):
                    slot.add(i + 1)
                if k == 'branch':
                    if intext(tgt[i]):
                        nxt.append(idx(tgt[i]))
                    if not cond_always[i]:
                        nxt.append(i + 2)
                elif k in ('call', 'jmpl_call'):
                    if k == 'call' and intext(tgt[i]):
                        nxt.append(idx(tgt[i]))
                        calls_from.add(idx(tgt[i]))
                    ret = i + 2
                    if ret < n and rows[ret][1] == 'unimp' and kind[ret] is None and (W[ret] >> 22) == 0 and W[ret] != 0:
                        ret += 1                  # structure-return marker after the slot
                    nxt.append(ret)
                elif k == 'jmpl' and i in tabjmp:
                    nxt.extend(idx(W[j]) for j in tabjmp[i])
            todo.extend(nxt)
        return normal, slot, calls_from
    tabjmp = {t['jmp']: t['words'] for t in tables}

    seeds = {idx(a) for a in named}
    unnamed_save = set()
    while True:
        normal, slot, calls_from = closure(seeds | unnamed_save)
        reached = normal | slot
        new = {i for i in range(n) if rows[i][1] == 'save' and rows[i][2].startswith('%sp,') and i not in reached
               and i not in tabset and is_flow_end_before(i)}
        if not new - unnamed_save:
            break
        unnamed_save |= new
    unconfirmed = sorted(i for i in range(n) if i not in reached and i not in tabset)
    unconf_save = sorted(i for i in range(n) if rows[i][1] == 'save' and rows[i][2].startswith('%sp,') and i not in normal
                         and i not in unnamed_save)
    call_entries = {i for i in calls_from if rows[i][0] not in named}
    entries = sorted({idx(a) for a in named} | call_entries | unnamed_save)
    eaddr = [rows[i][0] for i in entries]
    ekind = {}
    for i in entries:
        a = rows[i][0]
        ks = []
        if a in syms:
            ks.append('symbol')
        if a in imps:
            ks.append('imp')
        if i in call_entries:
            ks.append('call_target')
        if i in unnamed_save:
            ks.append('save_after_flow_end')
        ekind[a] = ks

    def func_of(i):
        k = bisect.bisect_right(entries, i) - 1
        return entries[k] if k >= 0 else None

    # 6. code references (from reached normal rows)
    slot_rows = {i + 1 for i in range(n - 1) if kind[i] is not None and not (kind[i] == 'branch' and cond_always[i] and annul[i])}

    def is_pair(j, rd):
        m = re.match(r'^(0x[0-9a-f]+),(%\w+),(%\w+)$', rows[j][2])
        return rows[j][1] in ('or', 'add') and m is not None and m.group(2) == rd
    refs = collections.defaultdict(set)      # referenced entry index -> referencing function entry index
    refkinds = collections.Counter()
    ptrs = {}
    for i in sorted(normal):
        k = kind[i]
        f = func_of(i)
        if k == 'call' and intext(tgt[i]):
            refs[func_of(idx(tgt[i]))].add(f)
            refkinds['call'] += 1
        elif k == 'branch' and intext(tgt[i]):
            g = func_of(idx(tgt[i]))
            if g != f:
                refs[g].add(f)
                refkinds['branch_other_function'] += 1
        elif k == 'jmpl' and i in tabjmp:
            for j in tabjmp[i]:
                g = func_of(idx(W[j]))
                if g != f:
                    refs[g].add(f)
                    refkinds['table_other_function'] += 1
        if rows[i][1] == 'sethi' and i not in slot_rows:
            rd = dest(rows[i][2])
            hv = int(rows[i][2].split(',')[0], 16)
            for j in range(i + 1, min(i + 40, n)):
                if j in tabset:
                    break
                if is_pair(j, rd):
                    ptrs[i] = (j, hv + int(rows[j][2].split(',')[0], 16))
                    break
                if writes(j, rd):
                    break
                if kind[j] is not None:          # only the delay slot of this transfer may complete the pair
                    if j + 1 < n and j + 1 not in tabset and is_pair(j + 1, rd):
                        ptrs[i] = (j + 1, hv + int(rows[j + 1][2].split(',')[0], 16))
                    break
    for i, (j, v) in ptrs.items():
        if intext(v) and idx(v) in set(entries):
            refs[idx(v)].add(func_of(i))
            refkinds['pointer'] += 1
    # data references (recorded only)
    entset = set(entries)
    dref = collections.Counter()
    for s in img['sections']:
        if s['size'] and s['offset'] and s['sectname'] != '__text':
            d = b[s['offset']:s['offset'] + s['size']]
            for o in range(0, len(d) - 3, 4):
                v = struct.unpack('>I', d[o:o + 4])[0]
                if intext(v) and idx(v) in entset and v % 4 == 0:
                    dref[idx(v)] += 1

    # 7. ownership
    tokof = {idx(a): t for a, t in tok.items()}

    def owners(e):
        res, todo, seen = set(), [e], {e}
        while todo:
            x = todo.pop()
            cs = refs.get(x, set())
            if not cs:
                res.add(('none',))
            for c in cs:
                if c is None:
                    res.add(('none',))
                elif c in tokof:
                    res.add(('tok', json.dumps(tokof[c])))
                elif c not in seen:
                    seen.add(c)
                    todo.append(c)
        return res
    owner = {}
    for e in entries:
        if e in tokof:
            owner[e] = ('tok', json.dumps(tokof[e]))
            continue
        o = owners(e)
        real = [x for x in o if x != ('none',)]
        owner[e] = real[0] if len(o) == 1 and real else ('conflict',) if len(real) > 1 else ('unassigned',)

    # 8. boundaries
    bad_rows = set(unconfirmed) | set(unconf_save) | rejwords | longrows
    bad_sorted = sorted(bad_rows)
    B = []
    for ra, rb in zip(runs796, runs796[1:]):
        ta = ('tok', json.dumps(tok[ra['entries'][0]]))
        tb = ('tok', json.dumps(tok[rb['entries'][0]]))
        lo_a, hi_b = max(ra['entries']), min(rb['entries'])
        li, hj = idx(lo_a), idx(hi_b)
        win = [e for e in entries if li < e < hj and e not in tokof]
        own = [owner[e] for e in win]
        k1 = bisect.bisect_right(bad_sorted, li)
        badin = k1 < len(bad_sorted) and bad_sorted[k1] < hj
        reasons = []
        if badin:
            reasons.append('suspect rows in window')
        if any(o not in (ta, tb) for o in own):
            reasons.append('unnamed entry not owned by A or B')
        aa = [i for i, o in zip(win, own) if o == ta]
        bb = [i for i, o in zip(win, own) if o == tb]
        if aa and bb and max(aa) > min(bb):
            reasons.append('order')
        lower = rows[(max(aa) if aa else li)][0] + 4
        upper = rows[min(bb)][0] if bb else hi_b
        decided = not reasons
        B.append(dict(a=ra['index'], b=rb['index'], a_key=ra['key'], b_key=rb['key'], a_last='0x%x' % lo_a, b_first='0x%x' % hi_b,
                      lower='0x%x' % (upper if decided else lower), upper='0x%x' % upper, decided=decided, reasons=reasons,
                      unnamed=len(win), unnamed_owned_a=len(aa), unnamed_owned_b=len(bb)))

    # 9. validation
    osym = collections.defaultdict(list)
    for a, ns in syms.items():
        for nm in ns:
            osym[nm].append(a)
    opt = json.load(open(OPT))
    vobjs = [(o['object'], o['variant'], o['obj'], o['obj_sha256']) for o in opt['objects']
             if (o['variant'] == 'V2' and o['verdict'] == 'OBJECT_MATCH') or ((o['object'], o['variant']) in EXTRA and o['verdict'] == 'OBJECT_MATCH')]
    p794 = json.load(open(P794))['objects']['inl_V2']
    assert p794['verdict'] == 'OBJECT_MATCH'
    vobjs.append(('x86-vfs_dnlc', 'inl_V2', P794_OBJ, p794['sha256']))
    bstart = {}
    for x in B:
        bstart.setdefault(int(x['upper'], 16), []).append(x)
    V = dict(objects=[], statics=0, statics_detected=0, owner_right=0, owner_wrong=0, owner_pending=0,
             boundary_checks=0, boundary_equal=0, boundary_wrong=0, boundary_undecided_containing=0, overcount=0,
             pointer_reloc=0, pointer_found=0, pointer_missing=0, pointer_extra=0, table_words=0, table_words_vanilla=0,
             multi_token_objects=[])
    for name, var, path, osha in vobjs:
        ob_b = open(path, 'rb').read()
        assert hashlib.sha256(ob_b).hexdigest() == osha, path
        ob = macho_obj.parse(ob_b)
        ot = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
        ext = [y for y in ob['symbols'] if not y['stab'] and y.get('ext') and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        sts = [y for y in ob['symbols'] if not y['stab'] and not y.get('ext') and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        ds = {a - y['value'] for y in ext for a in osym[y['name']]}
        assert len(ds) == 1, (name, len(ds))
        delta = ds.pop()
        start, end = ot['addr'] + delta, ot['addr'] + delta + ot['size']
        toks = {json.dumps(tok[y['value'] + delta]) for y in ext if y['value'] + delta in tok}
        if len(toks) != 1:
            V['multi_token_objects'].append(name)
        want = ('tok', toks.pop()) if len(toks) == 1 else None
        rec = dict(object=name, variant=var, start='0x%x' % start, end='0x%x' % end, statics=[], boundaries=[])
        stat_addr = {y['value'] + delta for y in sts}
        for y in sts:
            a = y['value'] + delta
            V['statics'] += 1
            det = idx(a) in entset
            V['statics_detected'] += det
            o = owner.get(idx(a))
            res = 'not_detected' if not det else 'right' if o == want else 'pending' if o in (('unassigned',), ('conflict',)) else 'wrong'
            if det:
                V['owner_' + ('right' if res == 'right' else 'pending' if res == 'pending' else 'wrong')] += 1
            rec['statics'].append(dict(name=y['name'], address='0x%x' % a, result=res, owner=list(o) if o else None))
        extaddr = {y['value'] + delta for y in ext}
        V['overcount'] += sum(1 for e in entries if start <= rows[e][0] < end and rows[e][0] not in extaddr and rows[e][0] not in stat_addr)
        for edge in (start, end):
            for x in B:
                if int(x['a_last'], 16) < edge <= int(x['b_first'], 16):
                    V['boundary_checks'] += 1
                    if x['decided']:
                        ok = int(x['upper'], 16) == edge
                        V['boundary_equal' if ok else 'boundary_wrong'] += 1
                    else:
                        ok = int(x['lower'], 16) <= edge <= int(x['upper'], 16)
                        V['boundary_undecided_containing' if ok else 'boundary_wrong'] += 1
                    rec['boundaries'].append(dict(edge='0x%x' % edge, decided=x['decided'], upper=x['upper'], lower=x['lower'], ok=ok))
        # pointers vs relocations
        obytes = ob_b[ot['offset']:ot['offset'] + ot['size']]
        oword = lambda off: struct.unpack('>I', obytes[off:off + 4])[0]
        symtab = ob['symbols']
        expect = {}
        vanilla = set()
        for _, r, pair in R.entries(ot['relocs']):
            t = R.type_name(r)
            if t == 'VANILLA' and r['length'] == 2 and not r['pcrel']:
                vanilla.add(r['address'])
            if t != 'HI22':
                continue
            v = R.split_value('HI22', oword(r['address']), pair)
            if r['scattered']:
                inside = ot['addr'] <= r['value'] < ot['addr'] + ot['size']
                iv = v + delta if inside else None
            elif r['extern']:
                nm = symtab[r['symbolnum']]['name']
                iv = osym[nm][0] + v if osym.get(nm) else None
            else:
                iv = v + delta if r['symbolnum'] == ot['index'] else None
            if iv is not None and intext(iv):
                expect[r['address'] + start] = iv
        got = {rows[i][0]: v for i, (j, v) in ptrs.items() if start <= rows[i][0] < end and intext(v)}
        V['pointer_reloc'] += len(expect)
        V['pointer_found'] += sum(1 for a, v in expect.items() if got.get(a) == v)
        V['pointer_missing'] += sum(1 for a, v in expect.items() if got.get(a) != v)
        V['pointer_extra'] += sum(1 for a, v in got.items() if expect.get(a) != v)
        rec['pointers'] = dict(reloc=len(expect), extra=sorted('0x%x' % a for a, v in got.items() if expect.get(a) != v),
                               missing=sorted('0x%x' % a for a, v in expect.items() if got.get(a) != v))
        for t in tables:
            for j in t['words']:
                if start <= rows[j][0] < end:
                    V['table_words'] += 1
                    V['table_words_vanilla'] += (rows[j][0] - start) in vanilla
        V['objects'].append(rec)
    V['objects_n'] = len(vobjs)
    passed = (V['owner_wrong'] == 0 and V['boundary_wrong'] == 0 and V['pointer_extra'] == 0
              and V['statics_detected'] == V['statics'] and V['boundary_checks'] > 0 and V['owner_right'] > 0
              and V['table_words'] == V['table_words_vanilla'])
    V['passed'] = passed

    # outputs
    couples = collections.Counter((rows[i][1], rows[i + 1][1]) for i in sorted(normal) if i + 1 < n and kind[i] not in (None, 'never')
                                  and not (kind[i] == 'branch' and cond_always[i] and annul[i]) and kind[i + 1] not in (None, 'never'))
    trap_end = min(a for a in syms if a > t0)          # the trap table runs from __text start to the next symbol
    S = dict(rows=n, agree=dict(agree), transfers_in_delay_slots={'%s;%s' % k: v for k, v in couples.items()}, trap_table=['0x%x' % t0, '0x%x' % trap_end], tables=len(tables), table_words=len(tabset), rejected_tables=rejected,
             longrows_outside_tables=len(longrows), named_entries=len(named), call_entries=len(call_entries),
             unnamed_save_entries=len(unnamed_save), entries=len(entries), unnamed_entries=len(entries) - len(named),
             unconfirmed_rows=len(unconfirmed), unconfirmed_rows_by_mnemonic=dict(collections.Counter(rows[i][1] for i in unconfirmed).most_common(12)),
             unconfirmed_rows_trap_table=sum(1 for i in unconfirmed if rows[i][0] < trap_end),
             unconfirmed_groups=sum(1 for k, i in enumerate(unconfirmed) if k == 0 or unconfirmed[k - 1] != i - 1),
             unconfirmed_save=len(unconf_save), pointers=len(ptrs), refkinds=dict(refkinds),
             unnamed_owner=dict(collections.Counter(owner[e][0] if owner[e][0] != 'tok' else ('unmapped' if 'unmapped' in owner[e][1] else 'keyed')
                                                    for e in entries if e not in tokof)),
             unnamed_unassigned_with_data_refs=sum(1 for e in entries if e not in tokof and owner[e] == ('unassigned',) and dref.get(e)),
             boundaries=len(B), decided=sum(x['decided'] for x in B),
             decided_percent=round(100.0 * sum(x['decided'] for x in B) / len(B), 2),
             decided_with_unnamed=sum(1 for x in B if x['decided'] and x['unnamed']),
             undecided_reasons=dict(collections.Counter(r for x in B if not x['decided'] for r in x['reasons'])),
             validation={k: v for k, v in V.items() if k != 'objects'})
    with open(out_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['a_run', 'b_run', 'a_key', 'b_key', 'a_last_seed', 'b_first_seed', 'lower', 'upper', 'decided', 'reasons',
                           'unnamed', 'owned_a', 'owned_b']) + '\n')
        for x in B:
            f.write('\t'.join(map(str, [x['a'], x['b'], x['a_key'] or 'unmapped', x['b_key'] or 'unmapped', x['a_last'], x['b_first'],
                                        x['lower'], x['upper'], int(x['decided']), ';'.join(x['reasons']), x['unnamed'],
                                        x['unnamed_owned_a'], x['unnamed_owned_b']])) + '\n')
    tool = os.path.abspath(__file__)
    json.dump(dict(plan='797', note=NOTE[2:], summary=S,
                   inputs={p: sha(p) for p in (IMG, LISTING, SYMS, MAP, OPT, P794, P794_OBJ)},
                   tools={os.path.basename(p): sha(p) for p in (tool, R.__file__, macho_obj.__file__)},
                   tables=[dict(jmp='0x%x' % rows[t['jmp']][0], start='0x%x' % rows[t['words'][0]][0], words=len(t['words'])) for t in tables],
                   entries=[dict(address='0x%x' % rows[e][0], kinds=ekind[rows[e][0]], owner=list(owner[e]), data_refs=dref.get(e, 0),
                                 callers=sorted('0x%x' % rows[c][0] for c in refs.get(e, set()) if c is not None)) for e in entries],
                   unconfirmed_rows=['0x%x' % rows[i][0] for i in unconfirmed],
                   unconfirmed_save=['0x%x' % rows[i][0] for i in unconf_save],
                   boundaries=B, validation=V), open(out_json, 'w'), indent=1)
    print(json.dumps(S, indent=1, ensure_ascii=False)[:5000])


if __name__ == '__main__':
    main(*sys.argv[1:3])
