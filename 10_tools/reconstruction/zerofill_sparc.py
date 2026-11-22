#!/usr/bin/env python3
"""zerofill_sparc.py -- plan 825 (M5-SPARC-8): reference-inferred placement of the __DATA,__bss section of SPARC objects
whose only object-level L1 reason is '__DATA,__bss: unverified' (the SPARC counterpart of zerofill_check.py, which is
i386/m68k only and is not changed).

Every relocation into the zero-fill section Z is a HI22 or LO10 instruction field with its own PAIR; V is the object value
it encodes (sparc_reloc.split_value).  With the image field of the same instruction (site placed by the source section's
symbol delta):
    HI22 h:  d in [1024*h - V, 1024*h - V + 1023]   (mod 2^32)
    LO10 l:  d == l - V                              (mod 1024)
One HI22 interval holds at most one value of a given residue, so with both kinds the solution is unique or absent.
The candidate address is (Z.addr + d) mod 2^32 (l1_sparc.placed_delta form).  Checks as zerofill_check.py: object
section alignment, inside the zero-fill image section of the same name, no image symbol inside, no overlap with known
ranges (none for SPARC bss now) or with the other candidates, field targets in range (scattered: r_value, D025), equal
to L1's inferred placement.  Negative check: the first LO10 field +4 (mod 1024) must make the constraints inconsistent.
D019 covers one record only; decision D188 (plan 825.7) extends it to a split single reference (one HI22 and one LO10,
neither scattered nor pc-relative): with every placement check passing and the negative check undetected it is
'reference-inferred-single'.

  python3 10_tools/reconstruction/zerofill_sparc.py RECORD.json
"""
import sys, os, json, struct, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import l1_sparc as L
import m5_sparc_probe as P

M, B = 1 << 32, 1024
FNFIX = '09_validation/reconstruction/m5-sparc-fnfix-20261114.json'
TTY824 = ('V815__L2_345__tty.o', '08_build/runs/m3p824-cc/out/V824__L2_345__tty.o')
REASON = ['__DATA,__bss: unverified']
S_ZEROFILL = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_zerofill_sparc.py) ----
def hi_intervals(h, V):
    """the half-open intervals of d (mod 2^32) allowed by a HI22 field h for object value V."""
    s = (B * h - V) % M
    return [(s, s + B)] if s + B <= M else [(s, M), (0, s + B - M)]


def intersect(a, b):
    out = []
    for x0, x1 in a:
        for y0, y1 in b:
            lo, hi = max(x0, y0), min(x1, y1)
            if lo < hi:
                out.append((lo, hi))
    return out


def solve(his, los):
    """(d, why): his = [(h, V)], los = [(l, V)]."""
    if not his or not los:
        return None, 'needs HI22 and LO10 references'
    res = {(l - V) % B for l, V in los}
    if len(res) != 1:
        return None, 'LO10 residues differ'
    r = res.pop()
    iv = [(0, M)]
    for h, V in his:
        iv = intersect(iv, hi_intervals(h, V))
        if not iv:
            return None, 'HI22 intervals do not meet'
    cands = set()
    for lo, hi in iv:
        v = lo + ((r - lo) % B)
        while v < hi:
            cands.add(v)
            v += B
    if len(cands) != 1:
        return None, '%d candidates' % len(cands)
    return cands.pop(), 'unique'


def place(z_addr, d):
    return (z_addr + d) % M


def target_in_range(rec, z_addr, z_size):
    """D025: a scattered record is range-checked by its r_value, an ordinary one by its object value."""
    t = rec['r_value'] if rec['scattered'] else rec['V']
    return 0 <= t - z_addr < z_size


def split_single(checks_ok, negative_detected, recs):
    """D188: one HI22 and one LO10 record, neither scattered nor pc-relative, all checks passing, negative undetected."""
    kinds = collections.Counter(r['type'] for r in recs)
    return bool(checks_ok and not negative_detected and kinds == {'HI22': 1, 'LO10': 1}
                and not any(r['scattered'] or r.get('pcrel', True) for r in recs))


def conclude(checks_ok, negative_detected, single=False):
    """reference-inferred; reference-inferred-single (D019 for i386, D188 for the SPARC split reference); fail."""
    if checks_ok and negative_detected:
        return 'reference-inferred'
    if checks_ok and not negative_detected and single:
        return 'reference-inferred-single'
    return 'fail'


# ---- file parts ----
def objects():
    F = json.load(open(FNFIX))
    out = []
    for o, r in F['objects'].items():
        p = TTY824[1] if o == TTY824[0] else r['path']
        out.append((o, p))
    assert len(out) == 221
    return out


def analyse(O, o, p):
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    z = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')][0]
    base = L.placements_from_image(O.img, p)
    c = L.compare(O.img, p, base, None, set(base))
    problems, recs = [], []
    for s in ob['sections']:
        for i, r, pr in R.entries(s['relocs']):
            t = R.type_name(r)
            if r['scattered']:
                to_z = L.sect_of(ob, r['value']) == z['index']
            else:
                to_z = (not r['extern']) and r['symbolnum'] == z['index']
            if not to_z:
                continue
            key = L.key(s)
            if key not in base:
                problems.append('source section %s has no symbol placement' % key)
                continue
            if t not in ('HI22', 'LO10') or r['pcrel'] or r['length'] != 2 or r['address'] % 4:
                problems.append('unsupported %s length %d pcrel %d at %s+%#x' % (t, r['length'], r['pcrel'], key, r['address']))
                continue
            if pr is None:
                problems.append('%s without PAIR at %s+%#x' % (t, key, r['address']))
                continue
            F = struct.unpack('>I', data[s['offset'] + r['address']:s['offset'] + r['address'] + 4])[0]
            V = R.split_value(t, F, pr) % M
            site = base[key] + r['address']
            g = O.img.read(site, 4)
            if g is None:
                problems.append('image site %#x not file-backed' % site)
                continue
            w = struct.unpack('>I', g)[0]
            recs.append(dict(section=key, address=r['address'], type=t, scattered=bool(r['scattered']), pcrel=bool(r['pcrel']),
                             r_value=r['value'] if r['scattered'] else None,
                             V=V, image_site=site, field=w & R.MASK[t]))
    his = [(x['field'], x['V']) for x in recs if x['type'] == 'HI22']
    los = [(x['field'], x['V']) for x in recs if x['type'] == 'LO10']
    d, why = solve(his, los) if not problems else (None, 'problems')
    res = dict(object=o, path=p, sha256=sha(p), l1_reasons=c['object_reasons'], section=dict(object_addr=z['addr'], size=z['size'], align=1 << z['align']),
               references=len(recs), kinds=dict(collections.Counter('%s %s' % (x['type'], 'scattered' if x['scattered'] else 'local') for x in recs)),
               problems=problems, solve=why, records=recs)
    if d is None:
        res['checks'] = {}
        res['conclusion'] = 'fail'
        return res
    lo = place(z['addr'], d)
    hi = lo + z['size']
    isec = [s for s in O.img.o['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    syms_in = sorted(y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT' and lo <= y['value'] < hi)
    chk = collections.OrderedDict()
    chk['range_not_wrapping'] = hi <= M
    chk['aligned'] = lo % (1 << z['align']) == 0
    chk['inside_zero_fill_image_section'] = any(s['addr'] <= lo and hi <= s['addr'] + s['size'] and (s['flags'] & 0xff) == S_ZEROFILL for s in isec)
    chk['no_image_symbol_inside'] = not syms_in
    chk['no_known_overlap'] = True                      # known SPARC bss ranges: none (plan 825.2-4); candidate overlaps below
    chk['field_targets_in_range'] = all(target_in_range(x, z['addr'], z['size']) for x in recs)
    chk['equal_to_l1_placement'] = c['placements'].get('__DATA,__bss') == lo
    res['candidate'] = [lo, hi]
    res['image_symbols_inside'] = syms_in
    res['scattered_addends'] = sorted({(x['V'] - x['r_value']) % M for x in recs if x['scattered']})
    # negative check: the first LO10 (sorted) +4 in its low ten bits
    first = sorted((x for x in recs if x['type'] == 'LO10'), key=lambda x: (x['section'], x['address']))[0]
    los2 = [((x['field'] + 4) % B if x is first else x['field'], x['V']) for x in recs if x['type'] == 'LO10']
    d2, why2 = solve(his, los2)
    res['negative_check'] = dict(changed=dict(section=first['section'], address=first['address']), detected=d2 is None, why=why2,
                                 shifted_candidate=None if d2 is None else [place(z['addr'], d2), place(z['addr'], d2) + z['size']])
    res['checks'] = chk
    return res


def main(out):
    O = P.OrigImg('sparc')
    rows = []
    for o, p in objects():
        pl = L.placements_from_image(O.img, p)
        c = L.compare(O.img, p, pl, None, set(pl))
        if c['object_reasons'] == REASON:
            rows.append(analyse(O, o, p))
    assert len(rows) == 21, len(rows)
    # candidate overlaps
    cand = sorted((r['candidate'][0], r['candidate'][1], r['object']) for r in rows if 'candidate' in r)
    over = [(a[2], b[2]) for a, b in zip(cand, cand[1:]) if a[1] > b[0]]
    for r in rows:
        if 'candidate' not in r:
            continue
        r['checks']['no_candidate_overlap'] = not any(r['object'] in x for x in over)
        ok = all(r['checks'].values()) and not r['problems']
        r['checks_ok'] = ok
        r['split_single'] = split_single(ok, r['negative_check']['detected'], r['records'])
        r['conclusion'] = conclude(ok, r['negative_check']['detected'], r['split_single'])
        r['classification'] = 'CODE+BSS_INFERRED' if r['conclusion'] in ('reference-inferred', 'reference-inferred-single') else None
    S = collections.OrderedDict()
    S['objects'] = len(rows)
    S['references'] = sum(r['references'] for r in rows)
    S['kinds'] = dict(sum((collections.Counter(r['kinds']) for r in rows), collections.Counter()))
    S['conclusions'] = dict(collections.Counter(r['conclusion'] for r in rows))
    S['split_single'] = sorted(r['object'] for r in rows if r.get('split_single'))
    S['code_bss_inferred'] = sorted(r['object'] for r in rows if r.get('classification'))
    S['candidate_overlaps'] = over
    S['tally'] = 'OBJECT_MATCH 159 + CODE+BSS_INFERRED %d' % len(S['code_bss_inferred'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=825, decision='D188 (split single reference, plan 825.7)', inputs={FNFIX: sha(FNFIX)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('zerofill_sparc.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py', 'm5_sparc_probe.py')},
                   known_bss_ranges=[], limits='diagnostic classification, not OBJECT_MATCH; no boundary certificate (not grade P); '
                                               'reference-inferred-single (D188) has no negative-check evidence',
                   summary=S, objects=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
