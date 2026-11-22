#!/usr/bin/env python3
"""m5_sparc_l1resolve.py -- plan 826 (M5-SPARC-9): finish two kinds of object-level L1 'unverified' outcomes with
evidence, without changing l1_sparc.py.

Rule A (ambiguous placement): for a section L1 leaves 'ambiguous k candidates', each infer() candidate is given as its
placement and L1 runs again; the rule holds when exactly one candidate leaves the section ok (no byte difference, no
differing or unverified reference, no object reason for it) and every other candidate makes it fail (byte or
reference differences).  It shows a unique passing member of L1's candidate set, not global uniqueness.
Rule B (unjoined literal HI22): a literal HI22 L1 leaves 'literal without a joined HI22/LO10' is verified when a
join_low pair (LO10, HI22) exists whose two relocations and the unjoined HI22 have the same target section and the
same complete PAIR-derived value V, the pair's content check is equal, and the unjoined HI22's image field equals the
witness HI22's image field; scattered relocations are not accepted.
An object whose __text has no byte or reference difference and whose reasons are all removed by the rules is
L1_RESOLVED_MATCH (kept apart from OBJECT_MATCH).

  python3 10_tools/reconstruction/m5_sparc_l1resolve.py RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sparc_reloc as R
import l1_sparc as L
import m5_sparc_probe as P

FNFIX = '09_validation/reconstruction/m5-sparc-fnfix-20261114.json'
TTY824 = ('V815__L2_345__tty.o', '08_build/runs/m3p824-cc/out/V824__L2_345__tty.o')
LIT_REASON = 'literal without a joined HI22/LO10'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_l1resolve.py) ----
def section_state(sec, reasons, key):
    """'ok', 'fail' or 'other' for a section entry of an L1 result."""
    if sec.get('byte_differences') or sec.get('refs_differ'):
        return 'fail'
    if sec.get('byte_differences') == 0 and not sec.get('refs_unverified') and not any(r.startswith(key + ':') for r in reasons):
        return 'ok'
    return 'other'


def rule_a(states):
    """index of the unique ok candidate when every other candidate fails, else None."""
    oks = [i for i, s in enumerate(states) if s == 'ok']
    if len(oks) == 1 and all(s == 'fail' for i, s in enumerate(states) if i != oks[0]):
        return oks[0]
    return None


def rule_b(x, joins):
    """witness for an unjoined literal HI22 x: joins = [dict(lo, hi, content, hi_field)], x = dict(lit, field, scattered).
    Returns (ok, why, witness index)."""
    if x['scattered']:
        return False, 'scattered HI22 not accepted', None
    for k, j in enumerate(joins):
        if j['lo']['lit'] == x['lit'] and j['hi']['lit'] == x['lit'] and not j['lo']['scattered'] and not j['hi']['scattered']:
            if j['content'] != 'equal':
                return False, 'witness content %s' % j['content'], k
            if j['hi_field'] != x['field']:
                return False, 'image HI22 field differs from the witness', k
            return True, 'witness join', k
    return False, 'no witness join with the same target and value', None


# ---- file parts ----
def objects():
    F = json.load(open(FNFIX))
    out = []
    for o, r in F['objects'].items():
        out.append((o, TTY824[1] if o == TTY824[0] else r['path']))
    assert len(out) == 221
    return out


def summary(c):
    return dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                sections={k: dict(placement=v['placement'], byte_differences=v.get('byte_differences'), refs_differ=v.get('refs_differ'),
                                  refs_unverified=v.get('refs_unverified')) for k, v in c['sections'].items() if v['size']})


def literal_items(O, p, placements):
    """(items, entries, joins) of __text under the given placements (l1_sparc.evaluate / join_low as compare uses them)."""
    import macho_obj
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    delta = {s['index']: placements[L.key(s)] - s['addr'] for s in ob['sections'] if placements.get(L.key(s)) is not None}
    ents = R.entries(ts['relocs'])
    items = [L.evaluate(O.img, ob, data, delta, ts, i, r, pr) for i, r, pr in ents]
    for it, (i, r, pr) in zip(items, ents):
        it['scattered'] = bool(r['scattered'])
    base = ts['addr'] + delta[ts['index']]
    joins = []
    for lo, hi, U in L.join_low(O.img, ob, data, delta, ts, items):
        res, why = L.lit_check(O.img, ob, data, lo['lit'][0], lo['lit'][1], U)
        hf = int.from_bytes(O.img.read(base + hi['a'], 4), 'big') & R.MASK['HI22']
        joins.append(dict(lo=dict(a=lo['a'], lit=list(lo['lit']), scattered=lo['scattered']), hi=dict(a=hi['a'], lit=list(hi['lit']), scattered=hi['scattered']),
                          U=U, content=res, why=why, hi_field=hf))
    joined_hi = {j['hi']['a'] for j in joins}
    unjoined = []
    for it in items:
        if it['t'] == 'HI22' and it['lit'] and it['a'] not in joined_hi:
            f = int.from_bytes(O.img.read(base + it['a'], 4), 'big') & R.MASK['HI22']
            unjoined.append(dict(a=it['a'], lit=list(it['lit']), scattered=it['scattered'], field=f))
    lo_unjoined = [it['a'] for it in items if it['t'] == 'LO10' and it['lit'] and it['a'] not in {j['lo']['a'] for j in joins}]
    return joins, unjoined, lo_unjoined


def resolve(O, o, p):
    base = L.placements_from_image(O.img, p)
    c0 = L.compare(O.img, p, base, None, set(base))
    rec = dict(object=o, path=p, sha256=sha(p), l1=summary(c0))
    if c0['object_verdict'] == 'OBJECT_MATCH':
        return None
    import macho_obj
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    amb = [k for k, v in c0['sections'].items() if v['size'] and str(v['placement']).startswith('ambiguous')]
    lit_unv = c0['sections'].get('__TEXT,__text', {}).get('refs_unverified')
    if not amb and not lit_unv:
        return None
    placements = dict(base)
    rule_a_res = {}
    if amb:
        delta = {s['index']: c0['placements'][L.key(s)] - s['addr'] for s in ob['sections'] if c0['placements'].get(L.key(s)) is not None}
        cands = L.infer(O.img, ob, data, delta)
        for k in amb:
            s = [x for x in ob['sections'] if L.key(x) == k][0]
            addrs = sorted(s['addr'] + L.placed_delta(s['addr'], v) for v in cands.get(s['index'], ()))
            trials = []
            for a in addrs:
                pl = dict(base)
                pl[k] = a
                c = L.compare(O.img, p, pl, None, set(pl))
                trials.append(dict(address=hex(a), state=section_state(c['sections'][k], c['object_reasons'], k), l1=summary(c)))
            i = rule_a([t['state'] for t in trials])
            rule_a_res[k] = dict(candidates=trials, chosen=None if i is None else trials[i]['address'])
            if i is not None:
                placements[k] = int(trials[i]['address'], 16)
    c1 = L.compare(O.img, p, placements, None, set(placements))
    rec['after_rule_a'] = summary(c1)
    rec['rule_a'] = rule_a_res
    # rule B on the final placements
    ts = c1['sections'].get('__TEXT,__text', {})
    rb = []
    if ts.get('refs_unverified') and c1['placements'].get('__TEXT,__text') is not None:
        joins, unjoined, lo_unj = literal_items(O, p, c1['placements'])
        for x in unjoined:
            ok, why, k = rule_b(x, joins)
            rb.append(dict(hi=hex(x['a']), lit=x['lit'], scattered=x['scattered'], image_field=x['field'], ok=ok, why=why,
                           witness=None if k is None else dict(lo=hex(joins[k]['lo']['a']), hi=hex(joins[k]['hi']['a']), U=hex(joins[k]['U']),
                                                               content=joins[k]['content'], hi_field=joins[k]['hi_field'])))
        rec['rule_b_unjoined_lo10'] = [hex(a) for a in lo_unj]
    rec['rule_b'] = rb
    # remaining reasons
    left = list(c1['object_reasons'])
    if ts:
        unv_left = (ts.get('refs_unverified') or 0) - sum(1 for x in rb if x['ok'])
        left = [r for r in left if not r.startswith('__TEXT,__text:')]
        if ts.get('byte_differences') or ts.get('refs_differ') or unv_left:
            left.append('__TEXT,__text: %s byte differences, %s refs differ, %d unverified after the rules' % (ts.get('byte_differences'), ts.get('refs_differ'), unv_left))
    rec['reasons_after'] = left
    rec['text_clean'] = bool(ts) and ts.get('byte_differences') == 0 and ts.get('refs_differ') == 0
    rec['result'] = 'L1_RESOLVED_MATCH' if (not left and rec['text_clean']) else 'unresolved'
    return rec


def main(out):
    O = P.OrigImg('sparc')
    rows = []
    for o, p in objects():
        r = resolve(O, o, p)
        if r is not None:
            rows.append(r)
    S = collections.OrderedDict()
    S['objects_examined'] = 221
    S['objects_with_rule_a_or_b'] = len(rows)
    S['ambiguous_sections'] = {r['object']: {k: v['chosen'] for k, v in r['rule_a'].items()} for r in rows if r['rule_a']}
    S['rule_b'] = {r['object']: dict(collections.Counter('ok' if x['ok'] else x['why'] for x in r['rule_b'])) for r in rows if r['rule_b']}
    S['l1_resolved_match'] = sorted(r['object'] for r in rows if r['result'] == 'L1_RESOLVED_MATCH')
    S['tally'] = 'OBJECT_MATCH 159 + CODE+BSS_INFERRED 21 + L1_RESOLVED_MATCH %d' % len(S['l1_resolved_match'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=826, inputs={FNFIX: sha(FNFIX)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_l1resolve.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py', 'm5_sparc_probe.py')},
                   limits='rule A shows a unique passing member of the L1 candidate set, not global placement uniqueness; '
                          'L1_RESOLVED_MATCH is not counted in OBJECT_MATCH without a user decision',
                   summary=S, objects=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
