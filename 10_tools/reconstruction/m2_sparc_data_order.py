#!/usr/bin/env python3
"""m2_sparc_data_order.py -- plan 799 (M2-SPARC-4): plan 798 plus (1) a cap of external data items at the largest
x86/m68k symbol gap of the same name and (2) a link-order rule for code-referenced data starts: a start whose
referencing owner O lies strictly between the text positions of the immediately preceding and following external
data symbols P and Q (both keyed and positioned), outside P's counterpart gap, in a gap whose decided code starts
are in non-decreasing position order, is O's.  The plan 798 module is imported unchanged; with both rules off this
tool reproduces the plan 798 record.  Read-only apart from the outputs.

  python3 10_tools/reconstruction/m2_sparc_data_order.py BOUNDARIES.tsv RECORD.json
"""
import sys, os, re, json, csv, hashlib, collections, struct, bisect, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import l1_sparc as L
import m2_sparc_data_owner as P8
from m2_sparc_data_owner import (transfer, slot_start_allowed, scan, contributions, verdict, solve, audit, NONE,
                                 IMG, IMG_SHA, LISTING, LISTING_SHA, SYMS, MAP, BND, BND_TSV, OPT, P794, P794_OBJ,
                                 EXTRA, DATASECT, ROW, sha)
from m2_sparc_text_map import keypath, archgen, REC as X86_REC, M68K_CC

D798 = '09_validation/reconstruction/m2-sparc-data-owner-20261113.json'
D798_TSV = '06_reconstruction/sparc-text-boundaries-data.tsv'
NOTE = '# plan 799: rule-based owners with the link-order rule and gap caps; not content equality, not SPARC sources'
# plan 799.2 step 4 (e): expected owners fixed before the run (address, forbidden owner token, kind)
REGRESSIONS = [(0xf010e09c, '"mach/mach_port_server.c"', 'biased base'), (0xf010e898, '"mach/mach_host_server.c"', 'biased base'),
               (0xf010e858, '"mach_debug/mach_debug_server.c"', 'biased base'), (0xf010f58c, '"mach/mach_server.c"', 'biased base'),
               (0xf010c704, '"bsd/netinet/ip_input.c"', '_inetdomain+0x14'), (0xf010c708, '"bsd/netinet/ip_input.c"', '_inetdomain+0x18'),
               (0xf010f398, '"bsd/specfs/fifo_vnodeops.c"', '_fifoinfo+4'), (0xf010f39c, '"bsd/specfs/fifo_vnodeops.c"', '_fifoinfo+8'),
               (0xf010f3a0, '"bsd/specfs/fifo_vnodeops.c"', '_fifoinfo+0xc')]


# ---- order rule (pure; tested by test_m2_sparc_data_order.py) ----
def gap_monotone(positions, pp, pq):
    """plan 799.2 step 2: decided code starts of a gap, in address order, have positions and never decrease within [pp, pq]."""
    seq = [pp] + list(positions) + [pq]
    return None not in seq and all(a <= b for a, b in zip(seq, seq[1:]))


def order_accept(s, O, tp, tq, pos, cap_p, gap_ok, section_ok):
    """(accepted, reason) for code start s with single referencing owner O; tp/tq: owners of the immediately
    preceding/following external data symbols (None when absent or pending); cap_p: P + its counterpart gap."""
    if not section_ok:
        return False, 'section order'
    if O not in pos:
        return False, 'O unpositioned'
    if tp is None or tq is None:
        return False, 'neighbour absent or pending'
    if tp not in pos or tq not in pos:
        return False, 'neighbour unpositioned'
    if not pos[tp] < pos[O] < pos[tq]:
        return False, 'order outside'
    if cap_p is None or s < cap_p:
        return False, 'inside P gap'
    if not gap_ok():
        return False, 'gap not monotone'
    return True, 'order'


def inside(wd, end):
    """the whole word [wd, wd+4) lies before end."""
    return wd + 4 <= end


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

    def gaps(path):
        """name -> distance to the next symbol (any kind) of the same data section, or to the section end."""
        ob = macho_obj.parse(open(path, 'rb').read())
        out = {}
        for s in ob['sections']:
            if s['sectname'] not in DATASECT or not s['size']:
                continue
            ys = sorted((y['value'], y['name'], bool(y.get('ext'))) for y in ob['symbols']
                        if not y['stab'] and y['kind'] == 'SECT' and y['sect'] == s['index'])
            for i, (v_, nm, e_) in enumerate(ys):
                if e_:
                    out[nm] = next((w for w, _, _ in ys[i + 1:] if w > v_), s['addr'] + s['size']) - v_
        return out
    xg, mg = {}, {}
    for o in rec:
        xg.update(gaps(o['obj']))
    for name in msrc:
        mg.update(gaps(os.path.join(M68K_CC, 'out', name)))
    capend = {}
    for a, ns in extnames.items():
        if extkey[a] is None:
            continue
        gs = [g for nm in ns for g in (xg.get(nm), mg.get(nm)) if g]
        assert gs, ns
        capend[a] = a + max(gs)
    byk = collections.defaultdict(list)
    for r_ in runs:
        byk[('tok', json.dumps(r_['key'] if r_['key'] is not None else ('unmapped', r_['index'])))].append(r_)
    pos = {t: v[0]['entries'][0] for t, v in byk.items() if len(v) == 1}
    section_ok, order_obs = {}, {}
    for k in DATASECT:
        groups = []
        for a in sorted(x for x in extnames if secof(x) == k and extkey[x] in pos):
            if not groups or groups[-1] != extkey[a]:
                groups.append(extkey[a])
        ps = [pos[t] for t in groups]
        section_ok[k] = len(set(groups)) == len(groups) and all(x < y for x, y in zip(ps, ps[1:]))
        order_obs[k] = dict(positioned_addresses=sum(1 for x in extnames if secof(x) == k and extkey[x] in pos),
                            groups=len(groups), increasing=section_ok[k])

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

    PRINT = P8.PRINT if hasattr(P8, 'PRINT') else set(range(0x20, 0x7f)) | {9, 10, 13}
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

    def item_owner_factory(items, cap_on, order_on):
        st, srt, exts = items

        def for_snapshot(fixed):
            cache, why, gapc = {}, {}, {}

            def single(s):
                fo = {fixed.get(f) for f in refby[s]}
                return fo.pop() if len(fo) == 1 and None not in fo else None

            def gap_ok(k, q):
                if (k, q) not in gapc:
                    P_, Q_ = exts[k][q - 1], exts[k][q]
                    lo, hi = bisect.bisect_right(srt[k], P_), bisect.bisect_left(srt[k], Q_)
                    seq = [single(x) for x in srt[k][lo:hi] if st[k][x] == 'code']
                    gapc[(k, q)] = gap_monotone([pos.get(o) for o in seq if o is not None], pos.get(extkey[P_]), pos.get(extkey[Q_]))
                return gapc[(k, q)]

            def start_owner(s, k):
                if s in cache:
                    return cache[s]
                if st[k][s] == 'ext':
                    o, w = extkey[s], 'ext' if extkey[s] else 'ext pending'
                else:
                    O, o = single(s), None
                    q = bisect.bisect_left(exts[k], s)
                    if O is None:
                        w = 'referencers'
                    elif q > 0 and extkey[exts[k][q - 1]] == O:
                        o, w = O, 'rule798'
                    elif not order_on:
                        w = 'not P'
                    else:
                        P_ = exts[k][q - 1] if q > 0 else None
                        Q_ = exts[k][q] if q < len(exts[k]) else None
                        ok, w = order_accept(s, O, extkey[P_] if P_ is not None else None, extkey[Q_] if Q_ is not None else None,
                                             pos, capend.get(P_) if P_ is not None else None,
                                             (lambda: gap_ok(k, q)) if P_ is not None and Q_ is not None else (lambda: False),
                                             section_ok[k])
                        if ok:
                            o = O
                cache[s], why[s] = o, w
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
                if e is not None and not inside(wd, e):          # plan 798.6
                    return None
                if cap_on and st[k][s] == 'ext' and s in capend and not inside(wd, capend[s]):   # plan 799.2 step 1
                    return None
                return start_owner(s, k)

            def reason(s, k):
                start_owner(s, k)
                return why[s]
            owner_of.start = item_start
            owner_of.start_owner = start_owner
            owner_of.reason = reason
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

    def run(hidden=frozenset(), order=None, cap_on=True, order_on=True):
        items = build_items(hidden)
        fac = item_owner_factory(items, cap_on, order_on)
        fixed0 = dict(seeds)
        fixed0.update({a: o for a, o in kept.items() if o[0] == 'tok'})
        res, rounds, fixed = solve(unresolved, fixed0, callers, words, fac, order)
        owner = dict(seeds)
        owner.update(kept)
        owner.update(res)
        return owner, rounds, fac(fixed), items
    o798, _, io798, it798 = run(cap_on=False, order_on=False)
    d798 = json.load(open(D798))
    assert {int(u['address'], 16): tuple(u['owner']) for u in d798['unnamed']} == {e: o798[e] for e in unnamed}, 'plan 798 owners'
    assert {(x['section'], int(x['address'], 16)): tuple(x['owner']) if x['owner'] else None for x in d798['item_starts']} == \
        {(k, a): io798.start_owner(a, k) for k in DATASECT for a in it798[0][k]}, 'plan 798 item owners'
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
    B798 = boundaries(o798)
    for x, y in zip(B798, d798['boundaries']):
        assert all(x[k] == y[k] for k in x), ('plan 798 boundary not reproduced', x, y)
    changed798 = [(x['a'], x['b']) for x, y in zip(Bn, B798) if y['decided'] and (not x['decided'] or x['upper'] != y['upper'])]
    lost798 = ['0x%x' % e for e in unnamed if o798[e][0] == 'tok' and owner[e] != o798[e]]
    new799 = [e for e in unnamed if owner[e][0] == 'tok' and o798[e][0] != 'tok']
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
                    via = 'none' if s is None else io_.reason(s, k)
                    res = 'pending' if o is None else 'right' if o == vo['want'] else 'wrong'
                    V['words_' + res] += 1
                    V['words_%s_via_%s' % (res, via)] += 1
                    r['words'][res] += 1
                    if res == 'right' and via == 'order':
                        r['words']['right_via_order'] += 1
                    if a in d['selftext']:
                        V['selftext_' + res] += 1
            for nm, a in vo['statics']:
                o = owner_.get(a)
                res = 'pending' if o is None or o[0] != 'tok' else 'right' if o == vo['want'] else 'wrong'
                V['statics_' + res] += 1
                if res == 'right' and kept.get(a, ('unassigned',))[0] != 'tok':
                    V['statics_right_from_data'] += 1
                if res == 'right' and o798[a][0] != 'tok':
                    V['statics_right_new_799'] += 1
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
        nxt = min(next((x for x in ith[1][k] if x > a), SEC[k]['addr'] + SEC[k]['size']), capend[a])
        ww = [w for w in range(a, nxt - 3, 4) if ioh(w) is not None and ioh(w) != extkey[a]]
        wo = [w for w in ww if ioh.reason(*ioh.start(w)) == 'order']
        sweep['wrong_words_via_order'] += len(wo)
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
    # (e) regressions with owners fixed before the run
    regs = []
    for addr, forbid, kind in REGRESSIONS:
        s, k = io.start(addr)
        so, wo_ = (io.start_owner(s, k) if s is not None else None), io(addr)
        bad = (so is not None and so[1] == forbid) or (wo_ is not None and wo_[1] == forbid)
        regs.append(dict(address='0x%x' % addr, kind=kind, forbidden=forbid, start='0x%x' % s if s is not None else None,
                         is_start=s == addr, start_owner=list(so) if so else None, start_reason=io.reason(s, k) if s is not None else None,
                         word_owner=list(wo_) if wo_ else None, passed=not bad and s == addr))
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
                  regressions=all(x['passed'] for x in regs), detector_extra=rc['extra'], detector_wrong=rc['wrong'],
                  reproduced_798=True, changed_798_boundaries=len(changed798), lost_798_owners=len(lost798),
                  sweep_wrong_words_via_order=sweep['wrong_words_via_order'], order_observation=section_ok)
    passed = (not edge and not data_bad and not recomp and not adj_bad and not changed797 and Vmain['words_wrong'] == 0
              and Vmain['statics_wrong'] == 0 and bo['wrong'] == 0 and checks['heldout_wrong'] == 0 and checks['regressions']
              and not changed798 and not lost798 and sweep['wrong_words_via_order'] == 0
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
    newly798 = ['%d/%d' % (x['a'], x['b']) for x, y in zip(Bn, B798) if x['decided'] and not y['decided']]
    coverage = dict(order_words_right=Vmain['words_right_via_order'], order_new_functions=len(new799),
                    order_statics_right=Vmain['statics_right_new_799'], order_new_boundaries=len(newly798),
                    order_rule='tested' if Vmain['words_right_via_order'] else 'not tested',
                    heldout_recovered_via_order=sum(h['own_words'].get('right_via_order', 0) for h in held))
    capcut = collections.Counter()
    for a, e in capend.items():
        k = secof(a)
        nxt = next((x for x in items[1][k] if x > a), SEC[k]['addr'] + SEC[k]['size'])
        capcut['keyed'] += 1
        capcut['shortened'] += e < nxt
    reasons_all = {k: dict(collections.Counter(io.reason(a, k) for a in items[0][k])) for k in DATASECT}

    # outputs
    st = items[0]
    starts_out = []
    for k in DATASECT:
        for a in sorted(st[k]):
            o = io.start_owner(a, k)
            starts_out.append(dict(section=k, address='0x%x' % a, kind=st[k][a], names=extnames.get(a, []), owner=list(o) if o else None,
                                   reason=io.reason(a, k), cap_end='0x%x' % capend[a] if a in capend else None,
                                   referencers=sorted('0x%x' % f for f in refby.get(a, ()))))
    cat = lambda o: o[0] if o[0] != 'tok' else ('unmapped' if 'unmapped' in o[1] else 'keyed')
    S = dict(references=len(refs), reference_values=len({r[2] for r in refs}), references_by_section=dict(collections.Counter(secof(r[2]) for r in refs)),
             references_by_kind=dict(collections.Counter(r[3] for r in refs)), references_all_values=len(allrefs),
             item_starts={k: dict(collections.Counter(st[k].values())) for k in DATASECT},
             item_starts_owned={k: sum(1 for a in st[k] if io.start_owner(a, k)) for k in DATASECT},
             ext_labels={'%s %s' % k: v for k, v in sorted(labels.items())},
             data_words_to_unnamed=sum(len(v) for v in words.values()), rounds=rounds,
             unnamed_owner_797=dict(collections.Counter(cat(o797[e]) for e in unnamed)),
             unnamed_owner_798=dict(collections.Counter(cat(o798[e]) for e in unnamed)),
             unnamed_owner=dict(collections.Counter(cat(owner[e]) for e in unnamed)), newly_assigned_797=len(new_assigned), newly_assigned_799=len(new799),
             decided_798=sum(x['decided'] for x in B798), newly_decided_799=newly798, order_observation=order_obs,
             start_reasons=reasons_all, gap_caps=dict(capcut),
             boundaries=len(Bn), decided_797=sum(x['decided'] for x in B797), decided=sum(x['decided'] for x in Bn),
             decided_percent=round(100.0 * sum(x['decided'] for x in Bn) / len(Bn), 2),
             newly_decided_797=['%d/%d' % (x['a'], x['b']) for x, y in zip(Bn, B797) if x['decided'] and not y['decided']],
             undecided_reasons=dict(collections.Counter(r for x in Bn if not x['decided'] for r in x['reasons'])),
             validation=dict(Vmain), boundary_observations=dict(bo), detector=dict(rc), sweep=dict(sweep),
             string_caps={k: dict(v) for k, v in strcut.items()}, coverage=coverage, checks=checks, passed=passed)
    if not passed:
        print(json.dumps(S, indent=1, ensure_ascii=False))
        raise SystemExit('plan 799 checks failed; no outputs written')
    with open(out_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['a_run', 'b_run', 'a_key', 'b_key', 'a_last_seed', 'b_first_seed', 'lower', 'upper', 'decided', 'reasons',
                           'unnamed', 'owned_a', 'owned_b', 'decided_797', 'decided_798', 'owned_new_799']) + '\n')
        for x, y, z in zip(Bn, B797, B798):
            win = [e for e in new799 if int(x['a_last'], 16) < e < int(x['b_first'], 16)]
            f.write('\t'.join(map(str, [x['a'], x['b'], x['a_key'] or 'unmapped', x['b_key'] or 'unmapped', x['a_last'], x['b_first'],
                                        x['lower'], x['upper'], int(x['decided']), ';'.join(x['reasons']), x['unnamed'],
                                        x['unnamed_owned_a'], x['unnamed_owned_b'], int(y['decided']), int(z['decided']), len(win)])) + '\n')
    tool = os.path.abspath(__file__)
    json.dump(dict(plan='799', note=NOTE[2:], summary=S,
                   inputs={p: sha(p) for p in (IMG, LISTING, SYMS, MAP, BND, BND_TSV, D798, D798_TSV, OPT, P794, P794_OBJ, X86_REC)},
                   tools={os.path.basename(p): sha(p) for p in (tool, P8.__file__, R.__file__, macho_obj.__file__, L.__file__,
                                                                os.path.join(os.path.dirname(tool), 'm2_sparc_text_map.py'))},
                   references=[['0x%x' % rows[i][0], '0x%x' % rows[j][0], '0x%x' % v, k] for i, j, v, k in refs],
                   item_starts=starts_out,
                   unnamed=[dict(address='0x%x' % e, owner_797=list(o797[e]), owner_798=list(o798[e]), owner=list(owner[e]),
                                 data_words=['0x%x' % w for w in words.get(e, ())],
                                 data_word_owners=[list(io(w)) if io(w) else None for w in words.get(e, ())]) for e in unnamed],
                   boundaries=Bn, validation=dict(summary=dict(Vmain), objects=Vper, heldout=held, sweep=dict(summary=dict(sweep), cases=sweep_cases),
                                                 regressions=regs, detector=dict(rc)),
                   history=[],
                   audits=dict(edges=[['0x%x' % c, '0x%x' % e] for c, e in edge], data=[['0x%x' % w, '0x%x' % e] for w, e in data_bad],
                               recomputed=['0x%x' % e for e in recomp], adjacency_new=['0x%x' % e for e in adj_bad],
                               adjacency_797=['0x%x' % e for e in adj_base])),
              open(out_json, 'w'), indent=1)
    print(json.dumps(S, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(*sys.argv[1:3])
