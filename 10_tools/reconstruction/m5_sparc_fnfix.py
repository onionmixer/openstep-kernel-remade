#!/usr/bin/env python3
"""m5_sparc_fnfix.py -- plan 823 (M5-SPARC-6): partial correction of function-level SPARC L1 verdicts.

Function-level L1 places __text so that one function starts at its original address; l1_sparc.evaluate then puts the
target of a local reference into the object's own __text at that same delta, which is wrong when the target is another
function whose distance differs in the original.  Only the references L1 reports as differing, that are own-__text local
references with an object target outside the function, are judged again: the target is mapped through the exact object
symbol(s) at the target address to the image __text address of the same name(s).  Everything else (other references,
dependency sections, section inference) is L1's result, so the correction is partial.

  python3 10_tools/reconstruction/m5_sparc_fnfix.py RECORD.json
"""
import sys, os, json, struct, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import l1_sparc as L
import m5_sparc_probe as P

ADOPT = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
COMMON = '09_validation/reconstruction/m5-sparc-common-20261114.json'   # plan 822: object verdicts of the seven replaced objects
RUN815, RUN822 = '08_build/runs/m3p815-cc/out', '08_build/runs/m3p822-cc/out'
V2 = {'v00': '08_build/runs/m5p821-sparc-v00/out/p821_v00__V815__L2_345__tty.o',
      'v02': '08_build/runs/m5p821-sparc-v02/out/p821_v02__V815__L2_345__tty.o'}
V2_TARGETS = ['_ttyopen', '_ttyclose']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_fnfix.py) ----
def obj_target(t, F, pair, site, width):
    """object address a relocation refers to (F = field word of the given width), or None when not handled."""
    if t in ('WDISP30', 'WDISP22'):
        return (site + R.disp_of(t, F)) & 0xffffffff
    if t in ('HI22', 'LO10'):
        if pair is None:
            return None
        return R.split_value(t, F, pair) & 0xffffffff
    if t == 'VANILLA':
        return F & ((1 << (8 * width)) - 1)
    return None


def map_target(names, image_addrs):
    """(image address or None, reason): names = object symbol names at the exact target; image_addrs(name) -> set of
    image __text addresses.  All names must agree on one address."""
    if not names:
        return None, 'no object symbol at the target'
    found = {}
    for n in names:
        a = image_addrs(n)
        if not a:
            return None, 'name %s not in the image __text' % n
        if len(a) != 1:
            return None, 'name %s has %d image addresses' % (n, len(a))
        found[n] = next(iter(a))
    if len(set(found.values())) != 1:
        return None, 'aliases map to different addresses'
    return next(iter(found.values())), 'symbol ' + ','.join(sorted(found))


def expected(t, m, site_img, width):
    """expected masked field for target image address m at image site site_img (None when not encodable)."""
    if t in ('WDISP30', 'WDISP22'):
        return R.disp_field(t, L.signed32(m - site_img))
    if t in ('HI22', 'LO10'):
        return R.split_field(t, m)
    if t == 'VANILLA':
        return m % (1 << (8 * width))
    return None


def verdict(byte_differences, refs_differ, refs_unverified, dep_states):
    """the l1_sparc function verdict rule (l1_sparc.py:311-316)."""
    if byte_differences or refs_differ or 'fail' in dep_states:
        return 'DIFF'
    if refs_unverified or 'unverified' in dep_states:
        return 'MATCH_UNVERIFIED'
    return 'MATCH'


def supports(after, before):
    """plan 821.3 support with real dependency states (unverified only)."""
    if after['status'] not in ('same', 'size-equal-MATCH_UNVERIFIED') or after['byte_differences'] or after['refs_differ']:
        return False
    du = lambda f: {k for k, v in f['data_sections'].items() if v == 'unverified'}
    return collections.Counter(after['refs_unverified']) <= collections.Counter(before['refs_unverified']) and du(after) <= du(before)


# ---- file parts ----
def image_text_addrs(O):
    t = O.text
    lo, hi = t['addr'], t['addr'] + t['size']
    idx = collections.defaultdict(set)
    for y in O.img.o['symbols']:
        if y['kind'] == 'SECT' and not y['stab'] and lo <= y['value'] < hi:
            idx[y['name']].add(y['value'])
    return lambda n: idx.get(n, set())


def object_report(O, ia, p):
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
    if not ts:
        return {}
    ts = ts[0]
    ents = collections.defaultdict(list)
    for _, r, pr in R.entries(ts['relocs']):
        ents[r['address']].append((r, pr, R.type_name(r)))
    at = collections.defaultdict(list)
    for y in ob['symbols']:
        if y['kind'] == 'SECT' and y['sect'] == ts['index'] and not y['stab']:
            at[y['value']].append(y['name'])
    base = L.placements_from_image(O.img, p)
    _, _, fs = P.functions(p)
    out = collections.OrderedDict()
    for nms, lo, hi in fs:
        nm = [x for x in nms if O.single(x) is not None]
        if not nm:
            continue
        A = O.single(nm[0])
        ext = O.extent(A)
        pl = dict(base)
        pl['__TEXT,__text'] = ts['addr'] + (A - (ts['addr'] + lo))
        d = L.compare(O.img, p, pl, None, set(pl))
        fl = [x for x in d['functions'] if x['section'] == '__TEXT,__text' and x['object_range'] == [lo, hi]]
        if len(fl) != 1:
            continue
        f = fl[0]
        refs = []
        still, newunv = 0, []
        for ra in f['ref_diff_offsets']:
            es = ents.get(ra, [])
            judged = None
            for r, pr, t in es:
                own = (L.sect_of(ob, r['value']) == ts['index']) if r['scattered'] else (not r['extern'] and r['symbolnum'] == ts['index'])
                if not own:
                    continue
                width = 1 << r['length']
                if t == 'VANILLA' and (r['pcrel'] or width not in (1, 2, 4)):
                    continue
                F = int.from_bytes(data[ts['offset'] + ra:ts['offset'] + ra + width], 'big')
                site = ts['addr'] + ra
                V = obj_target(t, F, pr, site, width)
                if V is None:
                    continue
                if ts['addr'] + lo <= V < ts['addr'] + hi or not (ts['addr'] <= V < ts['addr'] + ts['size']):
                    continue                           # inside the function, or not into the object __text: L1 stands
                m, why = map_target(at.get(V, []), ia)
                site_img = A + (ra - lo)
                mask = R.MASK.get(t, (1 << (8 * width)) - 1)
                got = int.from_bytes(O.img.read(site_img, width), 'big') & mask
                if m is None:
                    judged = dict(address=ra, type=t, object_target=hex(V), result='unverified', why=why)
                else:
                    e = expected(t, m, site_img, width)
                    if e is None:
                        judged = dict(address=ra, type=t, object_target=hex(V), result='unverified', why='not encodable at the image site')
                    else:
                        judged = dict(address=ra, type=t, object_target=hex(V), image_target=hex(m), why=why, expected=e, original=got,
                                      result='equal' if e == got else 'differs')
                break
            if judged is None:
                still += 1
                refs.append(dict(address=ra, result='differs (L1, not re-judged)'))
                continue
            refs.append(judged)
            if judged['result'] == 'differs':
                still += 1
            elif judged['result'] == 'unverified':
                newunv.append(judged['why'])
        unv = sorted(f['refs_unverified'] + newunv)
        dep = dict((str(k), v) for k, v in f['data_sections'].items())
        v_new = verdict(f['byte_differences'], still, unv, set(dep.values()))
        out[nm[0]] = dict(range=[lo, hi], size=hi - lo, extent=ext, byte_differences=f['byte_differences'],
                          l1=dict(verdict=f['verdict'], status=P.status(hi - lo, ext, f['verdict']), refs_differ=f['refs_differ'],
                                  refs_unverified=sorted(f['refs_unverified'])),
                          verdict=v_new, status=P.status(hi - lo, ext, v_new), refs_differ=still, refs_unverified=unv,
                          data_sections=dep, rejudged=refs)
    return out


def main(out):
    O = P.OrigImg('sparc')
    ia = image_text_addrs(O)
    A = json.load(open(ADOPT))
    c822 = {k: v[1] for k, v in json.load(open(COMMON))['summary']['object_match']['changed'].items()}
    rows = collections.OrderedDict()
    for x in A['rows']:
        o = x['output']
        q = os.path.join(RUN822, o.replace('V815__', 'V822__', 1))
        p = q if os.path.exists(q) else os.path.join(RUN815, o)
        assert (o in c822) == os.path.exists(q)
        rows[o] = dict(path=p, sha256=sha(p), object_verdict=c822.get(o, x['verdict']), functions=object_report(O, ia, p))
    assert len(rows) == 221 and sum(1 for r in rows.values() if 'm3p822' in r['path']) == 7
    fs = [(o, n, f) for o, r in rows.items() for n, f in r['functions'].items()]
    S = collections.OrderedDict()
    S['objects'] = len(rows)
    S['functions'] = len(fs)
    S['l1_status'] = dict(collections.Counter(f['l1']['status'] for _, _, f in fs))
    S['corrected_status'] = dict(collections.Counter(f['status'] for _, _, f in fs))
    S['transitions'] = dict(collections.Counter('%s -> %s' % (f['l1']['status'], f['status']) for _, _, f in fs if f['l1']['status'] != f['status']))
    S['changed_functions'] = [[o, n, f['l1']['status'], f['status']] for o, n, f in fs if f['l1']['status'] != f['status']]
    S['rejudged_references'] = dict(collections.Counter(r['result'] for _, _, f in fs for r in f['rejudged']))
    S['objects_all_functions_same_after'] = sorted(o for o, r in rows.items() if r['object_verdict'] != 'OBJECT_MATCH' and r['functions']
                                                   and all(f['status'] == 'same' for f in r['functions'].values()))
    # plan 821 V2 again
    rep = {k: object_report(O, ia, p) for k, p in V2.items()}
    tg = {n: dict(before=rep['v00'][n], after=rep['v02'][n], supported=supports(rep['v02'][n], rep['v00'][n])) for n in V2_TARGETS}
    worse = sorted(n for n in set(rep['v00']) & set(rep['v02']) if P.worse(rep['v00'][n], rep['v02'][n]))
    S['v2'] = dict(supported={n: t['supported'] for n, t in tg.items()}, worse=worse,
                   verdict='SPARC supported (m68k and x86 preserved in plan 821)' if all(t['supported'] for t in tg.values()) and not worse else 'not supported')
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=823, inputs={ADOPT: sha(ADOPT), COMMON: sha(COMMON)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   v2_objects={k: dict(path=p, sha256=sha(p)) for k, p in V2.items()},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_fnfix.py', 'l1_sparc.py', 'sparc_reloc.py', 'm5_sparc_probe.py', 'macho_obj.py')},
                   limits='partial correction: only L1-differing own-__text references with targets outside the function are judged '
                          'again; dependency sections, section inference and literal joins are L1 results and can carry the same defect',
                   summary=S, v2=dict(targets=tg, worse=worse), objects=rows), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'changed_functions'}, indent=1))
    for c in S['changed_functions']:
        print(c)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
