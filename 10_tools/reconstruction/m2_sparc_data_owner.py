#!/usr/bin/env python3
"""m2_sparc_data_owner.py -- plan 798 (M2-SPARC-3): owners of unnamed SPARC functions that are reached through
__data/__const tables, and the plan 797 boundaries decided again with that evidence.

  python3 10_tools/reconstruction/m2_sparc_data_owner.py BOUNDARIES.tsv RECORD.json

Code->data references: a reached `sethi` (not a delay slot, except the slot of a non-annulled conditional branch,
followed on the fall-through path only) and the straight-line uses of its register as base with an immediate in
[0, 0x3ff] (memory whitelist MEMOK, or add/or).  A reference is a path witness, not a unique value.  Item starts:
external data symbols and referenced values.  Item owner: external symbol -> its x86/m68k data-definition key
(plan 796 order), no correspondence -> pending; referenced start -> the single owner of all referencing functions
when it equals the owner of the immediately preceding external data symbol of the section.  Function owners: plan
797 reverse search plus the owners of the items whose words point at the function (plan 798.2 step 4), Jacobi
rounds to a fixed point; plan 797 results are kept.  Audits and validation: plan 798.2 steps 5 and 7.
Read-only apart from the outputs.
"""
import sys, os, re, json, csv, hashlib, collections, struct, bisect, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import l1_sparc as L
from m2_sparc_text_map import keypath, archgen, REC as X86_REC, M68K_CC

IMG = '03_original/sparc/binaries/mach_kernel'
IMG_SHA = '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
LISTING = '08_build/artifacts/m2p797/otool/image.txt'
LISTING_SHA = 'f8a6ce7c6ce4585ac10c8ba63c496fc473bbf306575c5f7f8df62573d057bc68'
SYMS = '03_original/sparc/inventory/symbols.tsv'
MAP = '09_validation/reconstruction/m2-sparc-text-map-20261113.json'
BND = '09_validation/reconstruction/m2-sparc-boundaries-20261113.json'
BND_TSV = '06_reconstruction/sparc-text-boundaries.tsv'
OPT = '09_validation/reconstruction/m0-sparc-opt-20261112.json'
P794 = '09_validation/reconstruction/m0-sparc-vfsdnlc-p794-20261112.json'
P794_OBJ = '08_build/runs/m0p794-d1/out/inl_V2__vfs_dnlc.o'
EXTRA = [('x86-label_subr', 'V0')]
DATASECT = ('__data', '__const')
REGRESSION = (0xf010e09c, '"mach/mach_port_server.c"')      # plan 798.2 step 7 (e)
NOTE = '# plan 798: rule-based owners from code and data-table references; not content equality, not SPARC sources'
ROW = re.compile(r'^([0-9a-f]{8})\t(\S*)\t?(.*)$')
NONE = ('none',)
HISTORY = ('plan 798.6: the first run (string cap absent) failed held-out test 7 (d): hiding _metalinks (0xf010c100) gave 10 '
           'vfs_lookup words to vfs_io through the string item 0xf010c0e8; no outputs were written')

INTLOAD = {0x00, 0x01, 0x02, 0x03, 0x09, 0x0a, 0x0d, 0x0f}
# ld ldub lduh ldd ldsb ldsh ldstub swap | st stb sth std | ldf ldfsr lddf | stf stfsr stdf
MEMOK = INTLOAD | {0x04, 0x05, 0x06, 0x07, 0x20, 0x21, 0x23, 0x24, 0x25, 0x27}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def sx(v, n):
    return (v ^ (1 << (n - 1))) - (1 << (n - 1))


# ---- decoder (pure; tested by test_m2_sparc_data_owner.py) ----
def transfer(w):
    """None, 'call', 'jmpl', 'cond' (conditional, slot not annulled), 'cond,a', 'ba', 'ba,a', 'bn', 'bn,a'."""
    o = w >> 30
    if o == 1:
        return 'call'
    if o == 0 and (w >> 22) & 7 in (2, 6, 7):
        c, a = (w >> 25) & 0xf, (w >> 29) & 1
        base = 'bn' if c == 0 else 'ba' if c == 8 else 'cond'
        return base + (',a' if a else '')
    if o == 2 and (w >> 19) & 0x3f == 0x38:
        return 'jmpl'
    return None


def slot_start_allowed(t):
    """may a sethi in the delay slot of transfer t start a reference (fall-through path of the slot)?"""
    return t in ('cond', 'bn')


def writes(w):
    """set of integer registers written, or None for a stop (window/PSR change, trap, rett, unimp, coprocessor)."""
    o, rd = w >> 30, (w >> 25) & 31
    if o == 1:
        return {15}
    if o == 0:
        op2 = (w >> 22) & 7
        if op2 == 4:
            return {rd}
        if op2 in (2, 6, 7):
            return set()
        return None
    op3 = (w >> 19) & 0x3f
    if o == 2:
        if op3 in (0x31, 0x36, 0x37, 0x39, 0x3a, 0x3c, 0x3d):    # wrpsr CPop1 CPop2 rett Ticc save restore
            return None
        if op3 in (0x30, 0x32, 0x33, 0x34, 0x35, 0x3b):          # wry wrwim wrtbr FPop1 FPop2 flush
            return set()
        return {rd}
    if op3 in (0x03, 0x13):                                       # ldd, ldda: even/odd pair
        return {rd & 30, rd | 1}
    if op3 in INTLOAD or (0x10 <= op3 <= 0x1f and (op3 & 0xf) in INTLOAD):
        return {rd}
    return set()


def use(w, rd):
    """(kind, immediate) when w uses rd as base with an immediate in [0, 0x3ff]; else None."""
    o = w >> 30
    if o not in (2, 3):
        return None
    op3 = (w >> 19) & 0x3f
    if (w >> 14) & 31 != rd or not (w >> 13) & 1 or w & 0x1fff > 0x3ff:
        return None
    if o == 2:
        return ('addr', w & 0x1fff) if op3 in (0x00, 0x02) else None
    return ('mem', w & 0x1fff) if op3 in MEMOK else None


def scan(W, starts_ok, barrier):
    """references [(sethi row, use row, value, kind)] from the rows i with starts_ok(i); barrier(j) stops before j."""
    out = []
    n = len(W)
    for i in range(n):
        w = W[i]
        if w >> 30 or (w >> 22) & 7 != 4 or not (w >> 25) & 31 or not starts_ok(i):
            continue
        rd, hv = (w >> 25) & 31, (w & 0x3fffff) << 10
        j, stop_after = i + 1, None
        while j < n and not barrier(j):
            x = W[j]
            wr = writes(x)
            if wr is None:
                break
            u = use(x, rd)
            if u is not None:
                out.append((i, j, (hv + u[1]) & 0xffffffff, u[0]))
            if rd in wr or (stop_after is not None and j >= stop_after):
                break
            t = transfer(x)
            if t is not None:
                if t in ('ba,a', 'bn,a'):
                    break
                stop_after = j + 1
            j += 1
    return out


# ---- ownership fixed point (pure) ----
def contributions(e, fixed, callers, words, item_owner):
    """plan 798.2 step 4: contribution set of unresolved e. fixed: entry -> owner for seeds (named + assigned)."""
    res, todo, seen = set(), [e], {e}
    while todo:
        x = todo.pop()
        cs, ws = callers.get(x, ()), words.get(x, ())
        if not cs and not ws:
            res.add(NONE)
        for c in cs:
            if c in fixed:
                res.add(fixed[c])
            elif c not in seen:
                seen.add(c)
                todo.append(c)
        for wd in ws:
            o = item_owner(wd)
            res.add(o if o is not None else NONE)
    return res


def verdict(cs):
    real = [x for x in cs if x != NONE]
    if len(cs) == 1 and real:
        return real[0]
    return ('conflict',) if len(real) > 1 else ('unassigned',)


def solve(unresolved, fixed0, callers, words, item_owner_for, order=None):
    """Jacobi rounds.  fixed0: entry -> owner (named seeds and kept plan 797 assignments).  item_owner_for(fixed)
    returns the word -> owner function of a snapshot.  Returns (owner of each unresolved entry, rounds, fixed)."""
    fixed = dict(fixed0)
    cur = {e: ('unassigned',) for e in unresolved}
    rounds = 0
    seq = list(unresolved) if order is None else list(order)
    while True:
        rounds += 1
        io = item_owner_for(fixed)
        new = {e: verdict(contributions(e, fixed, callers, words, io)) for e in seq}
        for e in seq:
            assert cur[e][0] in ('unassigned', 'conflict') or new[e] == cur[e], ('assignment changed', e, cur[e], new[e])
        if new == cur:
            return cur, rounds, fixed
        cur = new
        fixed = dict(fixed0)
        fixed.update({e: o for e, o in cur.items() if o[0] == 'tok'})


def audit(owner, named, callers, words, item_owner, unnamed):
    """plan 798.2 step 5 (edges, data, recomputed contributions); returns lists of violations."""
    edge, data, recomp = [], [], []
    decided = {e: o for e, o in owner.items() if o[0] == 'tok'}
    for e in unnamed:
        if e not in decided:
            continue
        for c in callers.get(e, ()):
            if c in decided and decided[c] != decided[e]:
                edge.append((c, e))
        for wd in words.get(e, ()):
            o = item_owner(wd)
            if o is not None and o != decided[e]:
                data.append((wd, e))
        others = {x: o for x, o in decided.items() if x != e}
        cs = contributions(e, others, callers, words, item_owner)
        if not cs <= {decided[e], NONE}:
            recomp.append(e)
    return edge, data, recomp


# ---- main ----
def main(out_tsv, out_json):
    b = open(IMG, 'rb').read()
    assert hashlib.sha256(b).hexdigest() == IMG_SHA
    assert sha(LISTING) == LISTING_SHA
    img = macho_obj.parse(b)
    T = [s for s in img['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    t0, t1 = T['addr'], T['addr'] + T['size']
    SEC = {s['sectname']: s for s in img['sections'] if s['sectname'] in DATASECT}
    assert set(SEC) == set(DATASECT) and SEC['__data']['segname'] == '__DATA' and SEC['__const']['segname'] == '__TEXT'
    secof = lambda v: next((k for k, s in SEC.items() if s['addr'] <= v < s['addr'] + s['size']), None)

    rows = []
    for line in open(LISTING, encoding='latin1').read().split('\n'):
        m = ROW.match(line)
        if m:
            rows.append((int(m.group(1), 16), m.group(2), m.group(3).strip()))
    n = len(rows)
    assert n * 4 == T['size'] and all(rows[i][0] == t0 + 4 * i for i in range(n))
    W = [struct.unpack('>I', b[T['offset'] + 4 * i:T['offset'] + 4 * i + 4])[0] for i in range(n)]
    idx = lambda a: (a - t0) // 4

    bnd = json.load(open(BND))
    E = bnd['entries']
    ent = [int(e['address'], 16) for e in E]
    assert ent == sorted(ent) and len(ent) == bnd['summary']['entries']
    eidx = {a: i for i, a in enumerate(ent)}
    kinds = {int(e['address'], 16): e['kinds'] for e in E}
    rec_owner = {int(e['address'], 16): tuple(e['owner']) for e in E}
    callers = {int(e['address'], 16): [int(c, 16) for c in e['callers']] for e in E}
    named = {a for a in ent if 'symbol' in kinds[a] or 'imp' in kinds[a]}
    unnamed = [a for a in ent if a not in named]
    tabset = set()
    for t in bnd['tables']:
        s = idx(int(t['start'], 16))
        tabset.update(range(s, s + t['words']))
    unconf = {idx(int(a, 16)) for a in bnd['unconfirmed_rows']}
    entryrows = {idx(a) for a in ent}
    func_of = lambda a: ent[bisect.bisect_right(ent, a) - 1]

    # tokens (plan 796/797)
    mp = json.load(open(MAP))
    tok, runs, prev = {}, [], object()
    for e in mp['entries']:
        if e['key'] != prev:
            runs.append(dict(index=len(runs), key=e['key'], entries=[]))
            prev = e['key']
        a = int(e['address'], 16)
        runs[-1]['entries'].append(a)
        tok[a] = ('tok', json.dumps(e['key'] if e['key'] is not None else ('unmapped', len(runs) - 1)))
    assert set(tok) == named and all(rec_owner[a] == tok[a] for a in named)
    seeds = {a: tok[a] for a in named}

    # 0. reproduction of plan 797 with data contributions off
    def owners797():
        out = {}
        for a in unnamed:
            out[a] = verdict(contributions(a, seeds, callers, {}, lambda w: None))
        return out
    o797 = owners797()
    assert all(o797[a] == rec_owner[a] for a in unnamed), 'plan 797 owners not reproduced'
    kept = {a: o for a, o in o797.items() if o[0] != 'unassigned'}       # plan 797 assignments and conflicts
    unresolved = [a for a in unnamed if a not in kept]

    def boundaries(owner):
        out = []
        for x, ra, rb in zip(bnd['boundaries'], runs, runs[1:]):
            assert (x['a'], x['b']) == (ra['index'], rb['index'])
            ta, tb = tok[ra['entries'][0]], tok[rb['entries'][0]]
            lo_a, hi_b = max(ra['entries']), min(rb['entries'])
            assert (x['a_last'], x['b_first']) == ('0x%x' % lo_a, '0x%x' % hi_b)
            win = [e for e in ent if lo_a < e < hi_b and e not in named]
            own = [owner[e] for e in win]
            reasons = []
            if 'suspect rows in window' in x['reasons']:
                reasons.append('suspect rows in window')
            if any(o not in (ta, tb) for o in own):
                reasons.append('unnamed entry not owned by A or B')
            aa = [e for e, o in zip(win, own) if o == ta]
            bb = [e for e, o in zip(win, own) if o == tb]
            if aa and bb and max(aa) > min(bb):
                reasons.append('order')
            lower = (max(aa) if aa else lo_a) + 4
            upper = min(bb) if bb else hi_b
            decided = not reasons
            out.append(dict(a=x['a'], b=x['b'], a_key=x['a_key'], b_key=x['b_key'], a_last=x['a_last'], b_first=x['b_first'],
                            lower='0x%x' % (upper if decided else lower), upper='0x%x' % upper, decided=decided, reasons=reasons,
                            unnamed=len(win), unnamed_owned_a=len(aa), unnamed_owned_b=len(bb)))
        return out
    full797 = dict(seeds)
    full797.update(o797)
    B797 = boundaries(full797)
    for x, y in zip(B797, bnd['boundaries']):
        assert all(x[k] == y[k] for k in x), ('plan 797 boundary not reproduced', x, y)

    # 1. code->data references
    tr = [transfer(w) for w in W]
    is_rett = lambda w: w >> 30 == 2 and (w >> 19) & 0x3f == 0x39
    slot_bad = {i + 1 for i in range(n - 1) if (tr[i] is not None and not slot_start_allowed(tr[i]) and tr[i] != 'ba,a') or is_rett(W[i])}
    starts_ok = lambda i: i not in tabset and i not in unconf and i not in slot_bad
    barrier = lambda j: j in tabset or j in entryrows or j in unconf
    allrefs = scan(W, starts_ok, barrier)
    refs = [r for r in allrefs if secof(r[2]) is not None]
    refby = collections.defaultdict(set)
    for i, j, v, k in refs:
        refby[v].add(func_of(rows[j][0]))

    # 2./3. item starts and external keys
    rec = json.load(open(X86_REC))['slice']['objects']

    def defs(path):
        ob = macho_obj.parse(open(path, 'rb').read())
        osec = {s['index']: (s['segname'], s['sectname']) for s in ob['sections']}
        return {y['name']: osec[y['sect']] for y in ob['symbols'] if not y['stab'] and y.get('ext') and y['kind'] == 'SECT'}
    xd, md = {}, {}
    for o in rec:
        assert sha(o['obj']) == o['obj_sha256']
        for nm, sc in defs(o['obj']).items():
            assert nm not in xd
            xd[nm] = (keypath(o['source']), sc)
    man = {}
    for line in open(os.path.join(M68K_CC, 'output.manifest')):
        h, sz, p = line.split()
        if p.endswith('.o'):
            man[os.path.basename(p)] = h
    cmds = [l.split() for l in open(os.path.join(M68K_CC, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    msrc = {os.path.basename(w[w.index('-o') + 1]): w[w.index('-c') + 1] for w in cmds}
    assert len(msrc) == 296 and set(msrc) == set(man)
    for name, src in msrc.items():
        p = os.path.join(M68K_CC, 'out', name)
        assert sha(p) == man[name]
        for nm, sc in defs(p).items():
            assert nm not in md
            md[nm] = (keypath(src), sc)
    extnames = collections.defaultdict(list)
    for r in csv.DictReader(open(SYMS), delimiter='\t'):
        if r['debug'] == '0':
            for k, s in SEC.items():
                if r['section'] == str(s['index']):
                    extnames[int(r['value'], 16)].append(r['name'])
    labels = collections.Counter()

    def name_key(nm, sect):
        x, m = xd.get(nm), md.get(nm)
        want = (SEC[sect]['segname'], sect)
        assert (x is None or x[1] == want) and (m is None or m[1] == want), nm
        if x and m:
            lab = 'agree' if x[0] == m[0] else 'arch' if archgen(x[0]) == archgen(m[0]) else 'conflict'
            key = x[0] if lab == 'agree' else archgen(x[0]) if lab == 'arch' else x[0] + '|' + m[0]
        elif x or m:
            lab, key = ('x86_only', x[0]) if x else ('m68k_only', m[0])
        else:
            lab, key = 'unmapped', None
        labels[(sect, lab)] += 1
        return key
    extkey = {}
    for a, ns in extnames.items():
        ks = {name_key(nm, secof(a)) for nm in ns}
        extkey[a] = ('tok', json.dumps(ks.pop())) if len(ks) == 1 and None not in ks else None

    def build_items(hidden=frozenset()):
        st = {k: {} for k in DATASECT}
        for a in extnames:
            if a not in hidden:
                st[secof(a)][a] = 'ext'
        for v in refby:
            st[secof(v)].setdefault(v, 'code')
        srt = {k: sorted(d) for k, d in st.items()}
        exts = {k: sorted(a for a in d if d[a] == 'ext') for k, d in st.items()}
        return st, srt, exts

    PRINT = set(range(0x20, 0x7f)) | {9, 10, 13}
    strend_cache = {}

    def strend(s):
        """plan 798.6: end (NUL + 1) when the bytes at s are >= 1 printable characters and a NUL; else None."""
        if s not in strend_cache:
            sc = SEC[secof(s)]
            o = j = sc['offset'] + s - sc['addr']
            lim = sc['offset'] + sc['size']
            while j < lim and b[j] in PRINT:
                j += 1
            strend_cache[s] = s + (j - o) + 1 if j < lim and j > o and b[j] == 0 else None
        return strend_cache[s]

    def item_owner_factory(items):
        st, srt, exts = items

        def for_snapshot(fixed):
            cache = {}

            def start_owner(s, k):
                if s in cache:
                    return cache[s]
                if st[k][s] == 'ext':
                    o = extkey[s]
                else:
                    fo = {fixed.get(f) for f in refby[s]}
                    o = None
                    if len(fo) == 1 and None not in fo:
                        O = fo.pop()
                        q = bisect.bisect_left(exts[k], s) - 1
                        if q >= 0 and extkey[exts[k][q]] == O:
                            o = O
                cache[s] = o
                return o

            def item_start(wd):
                k = secof(wd)
                q = bisect.bisect_right(srt[k], wd) - 1
                return (srt[k][q], k) if q >= 0 else (None, k)

            def owner_of(wd):
                s, k = item_start(wd)
                if s is None:
                    return None
                e = strend(s)
                if e is not None and wd + 4 > e:         # plan 798.6: the whole word must lie inside the string item
                    return None
                return start_owner(s, k)
            owner_of.start = item_start
            owner_of.start_owner = start_owner
            return owner_of
        return for_snapshot

    # data words pointing at unnamed entries
    unset = set(unnamed)
    words = collections.defaultdict(list)
    other = collections.Counter()
    for s in img['sections']:
        if s['size'] and s['offset'] and s['sectname'] != '__text':
            d = b[s['offset']:s['offset'] + s['size']]
            for o in range(0, len(d) - 3):
                v = struct.unpack('>I', d[o:o + 4])[0]
                if v in unset:
                    if s['sectname'] in DATASECT and o % 4 == 0:
                        words[v].append(s['addr'] + o)
                    else:
                        other[(s['sectname'], o % 4)] += 1
    assert not other, other

    def run(hidden=frozenset(), order=None):
        items = build_items(hidden)
        fac = item_owner_factory(items)
        fixed0 = dict(seeds)
        fixed0.update({a: o for a, o in kept.items() if o[0] == 'tok'})
        res, rounds, fixed = solve(unresolved, fixed0, callers, words, fac, order)
        owner = dict(seeds)
        owner.update(kept)
        owner.update(res)
        return owner, rounds, fac(fixed), items
    owner, rounds, io, items = run()
    for name, order in (('reverse', unresolved[::-1]), ('shuffled', random.Random(798).sample(unresolved, len(unresolved)))):
        o2, _, _, _ = run(order=order)
        assert o2 == owner, 'order dependence: ' + name

    # 5. audits
    edge, data_bad, recomp = audit(owner, named, callers, words, io, unnamed)
    nearest = sorted(named)

    def adjacent(e, own):
        k = bisect.bisect_left(nearest, e)
        cand = {seeds[nearest[k - 1]]} | ({seeds[nearest[k]]} if k < len(nearest) else set())
        return own[e] in cand
    new_assigned = [e for e in unresolved if owner[e][0] == 'tok']
    adj_bad = [e for e in new_assigned if not adjacent(e, owner)]
    adj_base = [e for e in kept if kept[e][0] == 'tok' and not adjacent(e, owner)]
    # 6. boundaries
    Bn = boundaries(owner)
    changed797 = [x for x, y in zip(Bn, B797) if y['decided'] and (not x['decided'] or x['upper'] != y['upper'])]

    def compare_run(oh, ioh):
        """plan 798.6: a hidden-symbol run against the main run: owner changes, whether the run's own audits catch
        them, and boundaries newly decided or moved."""
        lost = [e for e in unnamed if owner[e][0] == 'tok' and oh[e][0] != 'tok']
        other = [e for e in unnamed if oh[e][0] == 'tok' and oh[e] != owner[e]]
        ed, da, rc_ = audit(oh, named, callers, words, ioh, unnamed)
        adj = [e for e in unresolved if oh[e][0] == 'tok' and not adjacent(e, oh)]
        caught = bool(ed or da or rc_ or adj)
        moved = [(x['a'], x['b']) for x, y in zip(boundaries(oh), Bn) if x['decided'] and (not y['decided'] or x['upper'] != y['upper'])]
        return dict(lost=len(lost), to_other=['0x%x' % e for e in other], caught=caught, audits=[len(ed), len(da), len(rc_), len(adj)],
                    boundaries_moved=moved, uncaught=bool(other) and not caught)

    # 7. validation
    osym = collections.defaultdict(list)
    for r in csv.DictReader(open(SYMS), delimiter='\t'):
        if r['debug'] == '0':
            osym[r['name']].append(int(r['value'], 16))
    opt = json.load(open(OPT))
    vobjs = [(o['object'], o['variant'], o['obj'], o['obj_sha256']) for o in opt['objects']
             if (o['variant'] == 'V2' and o['verdict'] == 'OBJECT_MATCH') or ((o['object'], o['variant']) in EXTRA and o['verdict'] == 'OBJECT_MATCH')]
    p794 = json.load(open(P794))['objects']['inl_V2']
    assert p794['verdict'] == 'OBJECT_MATCH'
    vobjs.append(('x86-vfs_dnlc', 'inl_V2', P794_OBJ, p794['sha256']))
    assert len(vobjs) == bnd['validation']['objects_n']
    limg = L.Image(IMG)
    VO = []
    for name, var, path, osha in vobjs:
        ob_b = open(path, 'rb').read()
        assert hashlib.sha256(ob_b).hexdigest() == osha
        ob = macho_obj.parse(ob_b)
        pl = L.placements_from_image(limg, path)
        res = L.compare(limg, path, pl, None, set(pl))
        assert res['object_verdict'] == 'OBJECT_MATCH', name
        ot = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
        start = res['placements'][L.key(ot)]
        ext = [y for y in ob['symbols'] if not y['stab'] and y.get('ext') and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        sts = [y for y in ob['symbols'] if not y['stab'] and not y.get('ext') and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        ds = {a - y['value'] for y in ext for a in osym[y['name']]}
        assert ds == {start - ot['addr']}, name
        toks = {tok[y['value'] + start - ot['addr']] for y in ext if y['value'] + start - ot['addr'] in tok}
        want = toks.pop() if len(toks) == 1 else None
        place = {s['index']: res['placements'][L.key(s)] - s['addr'] for s in ob['sections'] if res['placements'].get(L.key(s)) is not None}
        dsec = []
        for s in ob['sections']:
            if s['sectname'] in DATASECT and s['size']:
                a0 = res['placements'][L.key(s)]
                assert a0 is not None and secof(a0) == s['sectname'] and secof(a0 + s['size'] - 1) == s['sectname'], name
                selftext = {a0 + r['address'] for _, r, p in R.entries(s['relocs'])
                            if R.type_name(r) == 'VANILLA' and not r['scattered'] and not r['extern'] and r['symbolnum'] == ot['index']}
                exts = {a0 + y['value'] - s['addr'] for y in ob['symbols'] if not y['stab'] and y.get('ext') and y['kind'] == 'SECT' and y['sect'] == s['index']}
                dsec.append(dict(sect=s['sectname'], start=a0, end=a0 + s['size'], selftext=selftext, ext=exts))
        lo10 = {}
        for _, r, pair in R.entries(ot['relocs']):
            if R.type_name(r) != 'LO10':
                continue
            ins = struct.unpack('>I', ob_b[ot['offset'] + r['address']:ot['offset'] + r['address'] + 4])[0]
            V = R.split_value('LO10', ins, pair)
            if r['scattered']:
                sc = next((s for s in ob['sections'] if s['size'] and s['addr'] <= r['value'] < s['addr'] + s['size']), None)
                iv = V + place[sc['index']] if sc is not None and sc['index'] in place else None
            elif r['extern']:
                nm = ob['symbols'][r['symbolnum']]['name']
                iv = osym[nm][0] + V if osym.get(nm) else None
            else:
                iv = V + place[r['symbolnum']] if r['symbolnum'] in place else None
            lo10[start + r['address']] = iv
        VO.append(dict(object=name, start=start, end=start + ot['size'], want=want,
                       statics=[(y['name'], y['value'] + start - ot['addr']) for y in sts], data=dsec, lo10=lo10))

    def evaluate(owner_, io_, items_):
        st = items_[0]
        V = collections.Counter()
        per = []
        for vo in VO:
            r = dict(object=vo['object'], words=collections.Counter(), statics=collections.Counter())
            for d in vo['data']:
                for a in range(d['start'] + (-d['start']) % 4, d['end'] - 3, 4):
                    o = io_(a)
                    s, k = io_.start(a)
                    via = 'none' if s is None else st[k][s]
                    res = 'pending' if o is None else 'right' if o == vo['want'] else 'wrong'
                    V['words_' + res] += 1
                    V['words_%s_via_%s' % (res, via)] += 1
                    r['words'][res] += 1
                    if a in d['selftext']:
                        V['selftext_' + res] += 1
            for nm, a in vo['statics']:
                o = owner_.get(a)
                res = 'pending' if o is None or o[0] != 'tok' else 'right' if o == vo['want'] else 'wrong'
                V['statics_' + res] += 1
                if res == 'right' and kept.get(a, ('unassigned',))[0] != 'tok':
                    V['statics_right_from_data'] += 1
                r['statics'][res] += 1
            r['words'], r['statics'] = dict(r['words']), dict(r['statics'])
            per.append(r)
        return V, per
    Vmain, Vper = evaluate(owner, io, items)
    # boundary observations (as plan 797)
    bo = collections.Counter()
    edges_seen = []
    for vo in VO:
        for edg in (vo['start'], vo['end']):
            for x in Bn:
                if int(x['a_last'], 16) < edg <= int(x['b_first'], 16):
                    edges_seen.append(edg)
                    if x['decided']:
                        bo['equal' if int(x['upper'], 16) == edg else 'wrong'] += 1
                    else:
                        bo['undecided_containing' if int(x['lower'], 16) <= edg <= int(x['upper'], 16) else 'wrong'] += 1
    bo['observations'], bo['addresses'] = len(edges_seen), len(set(edges_seen))
    # (d) hidden external data symbols, one object at a time
    held = []
    for vo in VO:
        hid = frozenset(a for d in vo['data'] for a in d['ext'])
        if not hid:
            continue
        assert hid <= set(extnames)
        oh, _, ioh, ith = run(hidden=hid)
        Vh, perh = evaluate(oh, ioh, ith)
        mine = [p for p in perh if p['object'] == vo['object']][0]
        held.append(dict(object=vo['object'], hidden=sorted('0x%x' % a for a in hid), words_wrong=Vh['words_wrong'],
                         statics_wrong=Vh['statics_wrong'], own_words=mine['words'], own_statics=mine['statics'],
                         **compare_run(oh, ioh)))
    # (h) every keyed external data symbol hidden alone (plan 798.6; regression/diagnostic, defined after the codex probe)
    sweep = collections.Counter()
    sweep_cases = []
    for a in sorted(x for x in extnames if extkey[x] is not None):
        oh, _, ioh, ith = run(hidden=frozenset({a}))
        k = secof(a)
        nxt = next((x for x in ith[1][k] if x > a), SEC[k]['addr'] + SEC[k]['size'])
        ww = [w for w in range(a, nxt - 3, 4) if ioh(w) is not None and ioh(w) != extkey[a]]
        cr = compare_run(oh, ioh)
        sweep['hidden'] += 1
        sweep['symbols_with_wrong_words'] += bool(ww)
        sweep['wrong_words'] += len(ww)
        sweep['owners_lost'] += cr['lost']
        sweep['owners_to_other'] += len(cr['to_other'])
        sweep['symbols_to_other_caught'] += bool(cr['to_other']) and cr['caught']
        sweep['symbols_uncaught'] += cr['uncaught']
        sweep['symbols_boundaries_moved'] += bool(cr['boundaries_moved'])
        if ww or cr['to_other'] or cr['boundaries_moved']:
            sweep_cases.append(dict(hidden='0x%x' % a, names=extnames[a], wrong_words=['0x%x' % w for w in ww], **cr))
    # (e) regression
    rs, rk = io.start(REGRESSION[0])
    reg = dict(start='0x%x' % rs if rs is not None else None, start_kind=items[0][rk].get(rs) if rs is not None else None,
               owner=list(io(REGRESSION[0])) if io(REGRESSION[0]) else None)
    reg['passed'] = rs == REGRESSION[0] and (io(REGRESSION[0]) is None or io(REGRESSION[0])[1] != REGRESSION[1])
    # (f) detector vs LO10
    det = collections.defaultdict(set)
    for i, j, v, k in refs:
        det[rows[j][0]].add(v)
    rc = collections.Counter()
    for vo in VO:
        for a, iv in vo['lo10'].items():
            if iv is None or secof(iv) is None:
                continue
            rc['lo10'] += 1
            rc['found' if det.get(a) == {iv} else 'wrong' if a in det else 'missing'] += 1
        for a, vs in det.items():
            if vo['start'] <= a < vo['end'] and (vo['lo10'].get(a) is None or secof(vo['lo10'][a]) is None):
                rc['extra'] += 1

    checks = dict(reproduced_797=True, order_independent=True, audit_edges=len(edge), audit_data=len(data_bad), audit_recomputed=len(recomp),
                  adjacency_new=len(adj_bad), adjacency_797_exceptions=['0x%x' % e for e in adj_base],
                  changed_797_boundaries=len(changed797), words_wrong=Vmain['words_wrong'], statics_wrong=Vmain['statics_wrong'],
                  boundary_wrong=bo['wrong'], heldout_wrong=sum(h['words_wrong'] + h['statics_wrong'] for h in held),
                  heldout_uncaught=sum(h['uncaught'] for h in held), heldout_boundaries_moved=sum(bool(h['boundaries_moved']) for h in held),
                  sweep_uncaught=sweep['symbols_uncaught'], sweep_boundaries_moved=sweep['symbols_boundaries_moved'],
                  regression=reg['passed'], detector_extra=rc['extra'], detector_wrong=rc['wrong'])
    passed = (not edge and not data_bad and not recomp and not adj_bad and not changed797 and Vmain['words_wrong'] == 0
              and Vmain['statics_wrong'] == 0 and bo['wrong'] == 0 and checks['heldout_wrong'] == 0 and reg['passed']
              and checks['heldout_uncaught'] == 0 and checks['heldout_boundaries_moved'] == 0
              and checks['sweep_uncaught'] == 0 and checks['sweep_boundaries_moved'] == 0
              and rc['extra'] == 0 and rc['wrong'] == 0 and Vmain['words_right'] > 0)
    strcut = {k: collections.Counter() for k in DATASECT}
    for k in DATASECT:
        for a in items[1][k]:
            e = strend(a)
            if e is None:
                continue
            nxt = next((x for x in items[1][k] if x > a), SEC[k]['addr'] + SEC[k]['size'])
            kind = items[0][k][a]
            strcut[k][kind + '_string_form'] += 1
            strcut[k][kind + '_shortened'] += e < nxt
    coverage = dict(code_start_words_right=Vmain['words_right_via_code'], statics_right_from_data=Vmain['statics_right_from_data'],
                    code_start_rule='tested' if Vmain['words_right_via_code'] else 'not tested',
                    data_attribution='tested' if Vmain['statics_right_from_data'] else 'not tested')

    # outputs
    st = items[0]
    starts_out = []
    for k in DATASECT:
        for a in sorted(st[k]):
            o = io.start_owner(a, k)
            starts_out.append(dict(section=k, address='0x%x' % a, kind=st[k][a], names=extnames.get(a, []), owner=list(o) if o else None,
                                   referencers=sorted('0x%x' % f for f in refby.get(a, ()))))
    cat = lambda o: o[0] if o[0] != 'tok' else ('unmapped' if 'unmapped' in o[1] else 'keyed')
    S = dict(references=len(refs), reference_values=len({r[2] for r in refs}), references_by_section=dict(collections.Counter(secof(r[2]) for r in refs)),
             references_by_kind=dict(collections.Counter(r[3] for r in refs)), references_all_values=len(allrefs),
             item_starts={k: dict(collections.Counter(st[k].values())) for k in DATASECT},
             item_starts_owned={k: sum(1 for a in st[k] if io.start_owner(a, k)) for k in DATASECT},
             ext_labels={'%s %s' % k: v for k, v in sorted(labels.items())},
             data_words_to_unnamed=sum(len(v) for v in words.values()), rounds=rounds,
             unnamed_owner_797=dict(collections.Counter(cat(o797[e]) for e in unnamed)),
             unnamed_owner=dict(collections.Counter(cat(owner[e]) for e in unnamed)), newly_assigned=len(new_assigned),
             boundaries=len(Bn), decided_797=sum(x['decided'] for x in B797), decided=sum(x['decided'] for x in Bn),
             decided_percent=round(100.0 * sum(x['decided'] for x in Bn) / len(Bn), 2),
             newly_decided=['%d/%d' % (x['a'], x['b']) for x, y in zip(Bn, B797) if x['decided'] and not y['decided']],
             undecided_reasons=dict(collections.Counter(r for x in Bn if not x['decided'] for r in x['reasons'])),
             validation=dict(Vmain), boundary_observations=dict(bo), detector=dict(rc), sweep=dict(sweep),
             string_caps={k: dict(v) for k, v in strcut.items()}, coverage=coverage, checks=checks, passed=passed)
    if not passed:
        print(json.dumps(S, indent=1, ensure_ascii=False))
        raise SystemExit('plan 798 checks failed; no outputs written')
    with open(out_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['a_run', 'b_run', 'a_key', 'b_key', 'a_last_seed', 'b_first_seed', 'lower', 'upper', 'decided', 'reasons',
                           'unnamed', 'owned_a', 'owned_b', 'decided_797', 'owned_from_data']) + '\n')
        for x, y in zip(Bn, B797):
            win = [e for e in unresolved if int(x['a_last'], 16) < e < int(x['b_first'], 16) and owner[e][0] == 'tok']
            f.write('\t'.join(map(str, [x['a'], x['b'], x['a_key'] or 'unmapped', x['b_key'] or 'unmapped', x['a_last'], x['b_first'],
                                        x['lower'], x['upper'], int(x['decided']), ';'.join(x['reasons']), x['unnamed'],
                                        x['unnamed_owned_a'], x['unnamed_owned_b'], int(y['decided']), len(win)])) + '\n')
    tool = os.path.abspath(__file__)
    json.dump(dict(plan='798', note=NOTE[2:], summary=S,
                   inputs={p: sha(p) for p in (IMG, LISTING, SYMS, MAP, BND, BND_TSV, OPT, P794, P794_OBJ, X86_REC)},
                   tools={os.path.basename(p): sha(p) for p in (tool, R.__file__, macho_obj.__file__, L.__file__,
                                                                os.path.join(os.path.dirname(tool), 'm2_sparc_text_map.py'))},
                   references=[['0x%x' % rows[i][0], '0x%x' % rows[j][0], '0x%x' % v, k] for i, j, v, k in refs],
                   item_starts=starts_out,
                   unnamed=[dict(address='0x%x' % e, owner_797=list(o797[e]), owner=list(owner[e]),
                                 data_words=['0x%x' % w for w in words.get(e, ())],
                                 data_word_owners=[list(io(w)) if io(w) else None for w in words.get(e, ())]) for e in unnamed],
                   boundaries=Bn, validation=dict(summary=dict(Vmain), objects=Vper, heldout=held, sweep=dict(summary=dict(sweep), cases=sweep_cases),
                                                 regression=reg, detector=dict(rc)),
                   history=[HISTORY],
                   audits=dict(edges=[['0x%x' % c, '0x%x' % e] for c, e in edge], data=[['0x%x' % w, '0x%x' % e] for w, e in data_bad],
                               recomputed=['0x%x' % e for e in recomp], adjacency_new=['0x%x' % e for e in adj_bad],
                               adjacency_797=['0x%x' % e for e in adj_base])),
              open(out_json, 'w'), indent=1)
    print(json.dumps(S, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(*sys.argv[1:3])
