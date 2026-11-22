#!/usr/bin/env python3
"""m2_sparc_data_map.py -- plan 800 (M2-SPARC-5): candidate object map of the SPARC original's __DATA,__data and
__TEXT,__const from the plan 799 anchors, and observations of __cstring, __bss and __common.

  python3 10_tools/reconstruction/m2_sparc_data_map.py MAP.tsv RECORD.json

Anchors: external data symbols with a key and code-referenced starts accepted by the plan 798 rule or the plan
799 order rule (owners, reasons and caps read from the SHA-checked plan 799 record; the references and the start
set are recomputed and compared).  Runs: consecutive anchors with the same owner token (a token, not an object).
Between runs only a transition corridor (last anchor of A, first anchor of B] is given; nothing is decided.
Validation: the placed data ranges of the plan 797 validation objects (plan 800.2 step 4).  Read-only apart from
the outputs.
"""
import sys, os, re, json, csv, hashlib, collections, struct, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import l1_sparc as L
import m2_sparc_data_owner as P8
from m2_sparc_data_owner import transfer, slot_start_allowed, scan, IMG, IMG_SHA, LISTING, LISTING_SHA, SYMS, MAP, BND, OPT, \
    P794, P794_OBJ, EXTRA, DATASECT, ROW, sha
from m2_sparc_text_map import keypath, archgen, REC as X86_REC, M68K_CC
from m2_m68k_text_map import lis

D799 = '09_validation/reconstruction/m2-sparc-data-order-20261113.json'
D799_TSV = '06_reconstruction/sparc-text-boundaries-order.tsv'
DOC = '01_resources/local_mirrors/nextdev-doc/NextDev/Reference/DevTools/Assembler/Part1_General/04_Directives.rtf'
OBS = ('__cstring', '__bss', '__common')
NOTE = '# plan 800: runs of same-token data anchors and transition corridors; not byte ownership, not SPARC sources'


# ---- pure parts (tested by test_m2_sparc_data_map.py) ----
def build_runs(anchors):
    """anchors: address-sorted [(address, owner, reason, names)] -> [dict(owner, anchors)] of consecutive equal owners."""
    out = []
    for a in anchors:
        if out and out[-1]['owner'] == a[1]:
            out[-1]['anchors'].append(a)
        else:
            out.append(dict(owner=a[1], anchors=[a]))
    return out


def validate_range(runs, lo, hi, want):
    """plan 800.2 step 4 for one placed range [lo, hi) of one section's runs."""
    inside = [a for r in runs for a in r['anchors'] if lo <= a[0] < hi]
    mine = [i for i, r in enumerate(runs) if r['owner'] == want]
    v = dict(anchors_inside=len(inside), foreign_inside=sum(1 for a in inside if a[1] != want), runs=len(mine))
    v['i'] = v['foreign_inside'] == 0
    v['ii'] = all(lo <= a[0] < hi for i in mine for a in runs[i]['anchors'])
    v['iii'] = (len(mine) == 1) if mine else 'untested'
    sides = {}
    if len(mine) == 1:
        i = mine[0]
        own = runs[i]['anchors']
        if i > 0:
            sides['start'] = runs[i - 1]['anchors'][-1][0] < lo <= own[0][0]
        if i + 1 < len(runs):
            sides['end'] = own[-1][0] < hi <= runs[i + 1]['anchors'][0][0]
    v['iv'] = sides if mine else 'untested'
    v['passed'] = v['i'] and v['ii'] and v['iii'] in (True, 'untested') and all(sides.values())
    return v


def main(out_tsv, out_json):
    b = open(IMG, 'rb').read()
    assert hashlib.sha256(b).hexdigest() == IMG_SHA and sha(LISTING) == LISTING_SHA
    img = macho_obj.parse(b)
    SEC = {s['sectname']: s for s in img['sections']}
    T = SEC['__text']
    t0 = T['addr']
    secof = lambda v: next((s['sectname'] for s in img['sections'] if s['size'] and s['addr'] <= v < s['addr'] + s['size']), None)
    d799 = json.load(open(D799))
    assert d799['summary']['passed']
    for p, h in d799['inputs'].items():
        assert sha(p) == h, p

    # 0. references recomputed with the plan 798 conditions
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
    ent = [int(e['address'], 16) for e in bnd['entries']]
    func_of = lambda a: ent[bisect.bisect_right(ent, a) - 1]
    tabset = set()
    for t in bnd['tables']:
        s = idx(int(t['start'], 16))
        tabset.update(range(s, s + t['words']))
    unconf = {idx(int(a, 16)) for a in bnd['unconfirmed_rows']}
    entryrows = {idx(a) for a in ent}
    tr = [transfer(w) for w in W]
    is_rett = lambda w: w >> 30 == 2 and (w >> 19) & 0x3f == 0x39
    slot_bad = {i + 1 for i in range(n - 1) if (tr[i] is not None and not slot_start_allowed(tr[i]) and tr[i] != 'ba,a') or is_rett(W[i])}
    allrefs = scan(W, lambda i: i not in tabset and i not in unconf and i not in slot_bad,
                   lambda j: j in tabset or j in entryrows or j in unconf)
    drefs = [['0x%x' % rows[i][0], '0x%x' % rows[j][0], '0x%x' % v, k] for i, j, v, k in allrefs if secof(v) in DATASECT]
    assert drefs == d799['references'], 'references differ from plan 799'
    extnames = collections.defaultdict(list)
    for r in csv.DictReader(open(SYMS), delimiter='\t'):
        if r['debug'] == '0':
            for k in DATASECT + OBS:
                if r['section'] == str(SEC[k]['index']):
                    extnames[(k, int(r['value'], 16))].append(r['name'])
    starts = {(k, a) for (k, a) in extnames if k in DATASECT} | {(secof(int(v, 16)), int(v, 16)) for _, _, v, _ in drefs}
    assert starts == {(x['section'], int(x['address'], 16)) for x in d799['item_starts']}, 'start set differs from plan 799'

    # positions (plan 796 runs)
    mp = json.load(open(MAP))
    truns, prev = [], object()
    for e in mp['entries']:
        if e['key'] != prev:
            truns.append([e['key'], int(e['address'], 16)])
            prev = e['key']
    nrun = collections.Counter(json.dumps(k) for k, _ in truns if k is not None)
    pos = {}
    for i, (k, a) in enumerate(truns):
        t = json.dumps(k if k is not None else ['unmapped', i])
        if k is None or nrun[json.dumps(k)] == 1:
            pos[t] = a
    seeds = {}
    ri, prev = -1, object()
    for e in mp['entries']:
        if e['key'] != prev:
            ri += 1
            prev = e['key']
        seeds[int(e['address'], 16)] = ('tok', json.dumps(e['key'] if e['key'] is not None else ('unmapped', ri)))
    owner = dict(seeds)
    owner.update({int(u['address'], 16): tuple(u['owner']) for u in d799['unnamed']})
    assert set(owner) == set(ent)

    # counterpart objects (sizes, COMMON)
    rec = json.load(open(X86_REC))['slice']['objects']
    man = {}
    for line in open(os.path.join(M68K_CC, 'output.manifest')):
        h, sz, p = line.split()
        if p.endswith('.o'):
            man[os.path.basename(p)] = h
    cmds = [l.split() for l in open(os.path.join(M68K_CC, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    msrc = {os.path.basename(w[w.index('-o') + 1]): w[w.index('-c') + 1] for w in cmds}
    assert len(msrc) == 296 and set(msrc) == set(man)
    cohort = []                       # (cohort, keypath, path)
    for o in rec:
        assert sha(o['obj']) == o['obj_sha256']
        cohort.append(('x86', keypath(o['source']), o['obj']))
    for name, src in sorted(msrc.items()):
        p = os.path.join(M68K_CC, 'out', name)
        assert sha(p) == man[name]
        cohort.append(('m68k', keypath(src), p))
    csize = {}
    common = {'x86': collections.Counter(), 'm68k': collections.Counter()}
    xdefs = set()
    for c, kp, p in cohort:
        ob = macho_obj.parse(open(p, 'rb').read())
        csize[(c, kp)] = {s['sectname']: s['size'] for s in ob['sections'] if s['sectname'] in DATASECT}
        for y in ob['symbols']:
            if not y['stab'] and y['kind'] == 'COMMON':
                common[c][y['name']] += 1
            if c == 'x86' and not y['stab'] and y['kind'] == 'SECT' and y.get('ext'):
                xdefs.add(y['name'])

    def counterpart(token, k):
        key = json.loads(token)
        if not isinstance(key, str):
            return None
        parts = key.split('|')
        out = {}
        for c in ('x86', 'm68k'):
            want = parts[0] if c == 'x86' else parts[-1]
            out[c] = sorted(v.get(k, 0) for (cc, kp), v in csize.items() if cc == c and (kp == want or archgen(kp) == want))
        return out

    # 1./2. anchors and runs
    xs = {k: sorted((int(x['address'], 16), x) for x in d799['item_starts'] if x['section'] == k) for k in DATASECT}
    RUNS, SUM = {}, {}
    for k in DATASECT:
        anchors = [(a, x['owner'][1], x['reason'], x['names']) for a, x in xs[k] if x['owner']]
        runs = build_runs(anchors)
        others = [a for a, x in xs[k] if not x['owner']]
        cap = {a: int(x['cap_end'], 16) for a, x in xs[k] if x['cap_end']}
        cnt = collections.Counter(r['owner'] for r in runs)
        end = SEC[k]['addr'] + SEC[k]['size']
        for i, r in enumerate(runs):
            f, l = r['anchors'][0][0], r['anchors'][-1][0]
            r['first'], r['last'] = f, l
            r['next_first'] = runs[i + 1]['anchors'][0][0] if i + 1 < len(runs) else None
            r['uncertain_inside'] = [a for a in others if f < a < l]
            r['split'] = cnt[r['owner']] > 1
            r['position'] = pos.get(r['owner'])
            key = json.loads(r['owner'])
            r['unpositioned'] = None if r['position'] is not None else ('split text token' if isinstance(key, str) and nrun[r['owner']] > 1
                                                                         else 'no text run')
            lim = r['next_first'] if r['next_first'] is not None else end
            r['caps_beyond'] = sum(1 for a, *_ in r['anchors'] if a in cap and cap[a] > lim)
            r['counterpart'] = counterpart(r['owner'], k)
        ps = [r['position'] for r in runs if r['position'] is not None]
        L_ = lis(ps)
        pr = [r for r in runs if r['position'] is not None]
        RUNS[k] = runs
        SUM[k] = dict(anchors=len(anchors), anchors_by_reason=dict(collections.Counter(a[2] for a in anchors)),
                      not_anchors_by_reason=dict(collections.Counter(x['reason'] for a, x in xs[k] if not x['owner'])),
                      not_anchor_ext_names=sum(len(x['names']) for a, x in xs[k] if not x['owner'] and x['kind'] == 'ext'),
                      runs=len(runs), owners=len(cnt), split_owners=sorted(o for o, c in cnt.items() if c > 1),
                      positioned_runs=len(ps), lis=len(L_), off_order=[(pr[i]['owner'], '0x%x' % pr[i]['first']) for i in range(len(pr)) if i not in set(L_)],
                      unpositioned=dict(collections.Counter(r['unpositioned'] for r in runs if r['unpositioned'])),
                      runs_with_uncertain_inside=sum(1 for r in runs if r['uncertain_inside']),
                      unaligned_anchors=['0x%x' % a[0] for a in anchors if a[0] % 4],
                      caps_beyond=sum(r['caps_beyond'] for r in runs),
                      edges=dict(section_start='0x%x' % SEC[k]['addr'], first_anchor='0x%x' % runs[0]['first'],
                                 last_anchor='0x%x' % runs[-1]['last'], section_end='0x%x' % end))

    # 4. validation (objects of plan 797; expected token from __text external symbols)
    osym = collections.defaultdict(list)
    for r in csv.DictReader(open(SYMS), delimiter='\t'):
        if r['debug'] == '0':
            osym[r['name']].append(int(r['value'], 16))
    opt = json.load(open(OPT))
    vobjs = [(o['object'], o['obj'], o['obj_sha256']) for o in opt['objects']
             if (o['variant'] == 'V2' and o['verdict'] == 'OBJECT_MATCH') or ((o['object'], o['variant']) in EXTRA and o['verdict'] == 'OBJECT_MATCH')]
    p794 = json.load(open(P794))['objects']['inl_V2']
    assert p794['verdict'] == 'OBJECT_MATCH'
    vobjs.append(('x86-vfs_dnlc', P794_OBJ, p794['sha256']))
    assert len(vobjs) == bnd['validation']['objects_n']
    limg = L.Image(IMG)
    VR, wants = [], collections.Counter()
    cover = collections.Counter()
    for name, path, osha in vobjs:
        assert sha(path) == osha
        ob = macho_obj.parse(open(path, 'rb').read())
        res = L.compare(limg, path, L.placements_from_image(limg, path), None, set(L.placements_from_image(limg, path)))
        assert res['object_verdict'] == 'OBJECT_MATCH', name
        ot = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
        st = res['placements'][L.key(ot)]
        ext = [y for y in ob['symbols'] if not y['stab'] and y.get('ext') and y['kind'] == 'SECT' and y['sect'] == ot['index']]
        assert {a - y['value'] for y in ext for a in osym[y['name']]} == {st - ot['addr']}, name
        toks = {seeds[y['value'] + st - ot['addr']] for y in ext if y['value'] + st - ot['addr'] in seeds}
        want = toks.pop()[1] if len(toks) == 1 else None
        for s in ob['sections']:
            if s['sectname'] in DATASECT and s['size']:
                a0 = res['placements'][L.key(s)]
                assert want is not None and secof(a0) == s['sectname'] and secof(a0 + s['size'] - 1) == s['sectname'], name
                wants[(want, s['sectname'])] += 1
                v = validate_range(RUNS[s['sectname']], a0, a0 + s['size'], want)
                v.update(object=name, section=s['sectname'], start='0x%x' % a0, end='0x%x' % (a0 + s['size']), want=want)
                VR.append(v)
                cover[(s['sectname'], 'bytes')] += s['size']
                if v['anchors_inside']:
                    cover[(s['sectname'], 'anchored_bytes')] += s['size']
                for a in RUNS[s['sectname']]:
                    for x in a['anchors']:
                        if a0 <= x[0] < a0 + s['size']:
                            cover[(s['sectname'], 'anchor_' + x[2])] += 1
                cover[(s['sectname'], 'sides')] += len(v['iv']) if isinstance(v['iv'], dict) else 0
    assert all(c == 1 for c in wants.values()), 'expected token shared by validation objects'
    regs = d799['validation']['regressions']
    anchor_at = {(k, a[0]): a for k in DATASECT for r in RUNS[k] for a in r['anchors']}
    reg_ok = all(x['passed'] for x in regs) and all(
        (secof(int(x['address'], 16)), int(x['address'], 16)) not in anchor_at
        or anchor_at[(secof(int(x['address'], 16)), int(x['address'], 16))][1] != x['forbidden'] for x in regs)
    V = dict(ranges=len(VR), passed_ranges=sum(v['passed'] for v in VR), failures=[v for v in VR if not v['passed']],
             untested_ranges=[(v['object'], v['section']) for v in VR if v['iii'] == 'untested'],
             sides_tested=sum(len(v['iv']) for v in VR if isinstance(v['iv'], dict)),
             coverage={'%s %s' % k: c for k, c in sorted(cover.items())},
             coverage_percent={k: dict(checked=round(100.0 * cover[(k, 'bytes')] / SEC[k]['size'], 2),
                                       anchored=round(100.0 * cover[(k, 'anchored_bytes')] / SEC[k]['size'], 2)) for k in DATASECT},
             regressions=reg_ok)
    passed = not V['failures'] and reg_ok

    # 5. observations
    sc = SEC['__cstring']
    data = b[sc['offset']:sc['offset'] + sc['size']]
    frag, p_ = {}, 0
    while p_ < len(data):
        q = data.index(b'\0', p_)
        frag[sc['addr'] + p_] = data[p_:q]
        p_ = q + 1
    obs = {}
    for k in OBS:
        refs_k = [(v, func_of(rows[j][0])) for i, j, v, kd in allrefs if secof(v) == k]
        tgt = collections.defaultdict(set)
        for v, f in refs_k:
            tgt[v].add(owner[f])
        single = {v: next(iter(o)) for v, o in tgt.items() if len(o) == 1 and next(iter(o))[0] == 'tok'}
        o = dict(references=len(refs_k), addresses=len(tgt), single_decided_owner=len(single),
                 several_decided_owners=sum(1 for v, oo in tgt.items() if len({x for x in oo if x[0] == 'tok'}) > 1),
                 external_names=sum(len(ns) for (kk, a), ns in extnames.items() if kk == k))
        if k == '__cstring':
            ne = {a for a, t in frag.items() if t}
            o.update(fragments=len(frag), nonempty=len(ne), empty=len(frag) - len(ne), distinct_nonempty=len({frag[a] for a in ne}),
                     referenced_fragment_starts=sum(1 for v in tgt if v in frag), referenced_empty=['0x%x' % v for v in tgt if v in frag and v not in ne])
            sr = build_runs([(v, single[v][1], 'string', []) for v in sorted(single)])
            ps = [pos[r['owner']] for r in sr if r['owner'] in pos]
            o.update(single_owner_runs=len(sr), positioned_runs=len(ps), lis=len(lis(ps)))
        if k == '__common':
            names = [nm for (kk, a), ns in extnames.items() if kk == k for nm in ns]
            o.update(x86_common=sum(1 for nm in names if nm in common['x86']), x86_common_several=sum(1 for nm in names if common['x86'][nm] > 1),
                     m68k_common=sum(1 for nm in names if nm in common['m68k']),
                     either=sum(1 for nm in names if nm in common['x86'] or nm in common['m68k']), x86_section_defined=sum(1 for nm in names if nm in xdefs))
        if k == '__bss':
            o.update(names=[nm for (kk, a), ns in extnames.items() if kk == k for nm in ns])
        obs[k] = o
    doc_line = open(DOC, 'rb').read().decode('latin1').split('\n')[585]
    obs['__cstring']['document'] = dict(path=DOC, line=586, merges='The link editor merges the like literal C strings' in doc_line.replace('  ', ' '))

    S = dict(sections=SUM, validation={k: v for k, v in V.items() if k != 'failures'}, validation_failures=len(V['failures']),
             observations=obs, passed=passed)
    if not passed:
        print(json.dumps(S, indent=1, ensure_ascii=False))
        print(json.dumps(V['failures'], indent=1))
        raise SystemExit('plan 800 checks failed; no outputs written')
    with open(out_tsv, 'w') as f:
        f.write(NOTE + '\n')
        f.write('\t'.join(['section', 'run', 'first_anchor', 'last_anchor', 'next_first', 'owner', 'anchors_ext', 'anchors_rule798',
                           'anchors_order', 'uncertain_inside', 'split', 'position', 'unpositioned', 'x86_sizes', 'm68k_sizes', 'caps_beyond']) + '\n')
        for k in DATASECT:
            for i, r in enumerate(RUNS[k]):
                c = collections.Counter(a[2] for a in r['anchors'])
                cp = r['counterpart'] or {}
                f.write('\t'.join(map(str, [k, i, '0x%x' % r['first'], '0x%x' % r['last'], '0x%x' % r['next_first'] if r['next_first'] else 'end',
                                            json.loads(r['owner']) if isinstance(json.loads(r['owner']), str) else 'unmapped#%d' % json.loads(r['owner'])[1],
                                            c['ext'], c['rule798'], c['order'], len(r['uncertain_inside']), int(r['split']),
                                            '0x%x' % r['position'] if r['position'] is not None else '', r['unpositioned'] or '',
                                            ','.join(map(str, cp.get('x86', []))), ','.join(map(str, cp.get('m68k', []))), r['caps_beyond']])) + '\n')
    tool = os.path.abspath(__file__)
    ins = (IMG, LISTING, SYMS, MAP, BND, D799, D799_TSV, OPT, P794, P794_OBJ, X86_REC,
           os.path.join(M68K_CC, 'output.manifest'), os.path.join(M68K_CC, 'run.cmd'), DOC)
    json.dump(dict(plan='800', note=NOTE[2:], summary=S, inputs={p: sha(p) for p in ins},
                   tools={os.path.basename(p): sha(p) for p in (tool, P8.__file__, R.__file__, macho_obj.__file__, L.__file__)},
                   runs={k: [dict(first='0x%x' % r['first'], last='0x%x' % r['last'], next_first='0x%x' % r['next_first'] if r['next_first'] else None,
                                  owner=r['owner'], anchors=[['0x%x' % a[0], a[2], a[3]] for a in r['anchors']],
                                  uncertain_inside=['0x%x' % a for a in r['uncertain_inside']], split=r['split'],
                                  position='0x%x' % r['position'] if r['position'] is not None else None, unpositioned=r['unpositioned'],
                                  counterpart=r['counterpart'], caps_beyond=r['caps_beyond']) for r in RUNS[k]] for k in DATASECT},
                   validation=VR), open(out_json, 'w'), indent=1)
    print(json.dumps(S, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main(*sys.argv[1:3])
