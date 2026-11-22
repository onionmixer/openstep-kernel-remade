#!/usr/bin/env python3
"""m5_sparc_triage.py -- plan 818 (M5-SPARC-1): dimension-by-dimension inventory of the 66 NOT_MATCH SPARC objects of
plan 815 (placement, raw bytes, references, dependencies, definitions, ranges).  No cause judgement, no instruction-level
classification.  Read-only apart from the record.

  python3 10_tools/reconstruction/m5_sparc_triage.py RECORD.json
"""
import sys, os, json, csv, bisect, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P
import m3_sparc_machdep as M

RUN = '08_build/runs/m3p815-cc/out'
REC = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
FUNCS = '06_reconstruction/sparc-functions-o7.tsv'
LIST = '08_build/artifacts/m2p797/otool/image.txt'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_triage.py) ----
def m2_extent(entries, a):
    """(extent, index) when a is an M2 entry, else (None, None)."""
    j = bisect.bisect_left(entries, a)
    if j < len(entries) and entries[j] == a and j + 1 < len(entries):
        return entries[j + 1] - a, j
    return None, None


def function_flags(size, sym_ext, m2_ext, f):
    """independent flags of one function range from its L1 function result f (or None when not placeable)."""
    if f is None:
        return dict(placed=False)
    return dict(placed=True, bytes_differ=f['byte_differences'] > 0, refs_differ=f['refs_differ'] > 0,
                inconclusive=f['verdict'] == 'MATCH_UNVERIFIED' or (f['verdict'] == 'DIFF' and not f['byte_differences'] and not f['refs_differ']),
                size_differs_symbol=size != sym_ext, size_differs_m2=(None if m2_ext is None else size != m2_ext))


def object_flags(funcs, defs_not_in_orig, unnamed):
    fs = [x['flags'] for x in funcs if x['flags'].get('placed')]
    code = any(x['bytes_differ'] for x in fs)
    refs = any(x['refs_differ'] for x in fs)
    inc = any(x['inconclusive'] for x in fs)
    return dict(code_bytes_differ=code, refs_only=(refs and not code), inconclusive_only=(inc and not code and not refs),
                unresolved_only=(not code and not refs and not inc and unnamed > 0),
                definitions_differ=bool(defs_not_in_orig), unnamed_ranges=unnamed, unplaced_functions=sum(1 for x in funcs if not x['flags'].get('placed')))


# ---- file parts ----
def main(out):
    rec = json.load(open(REC))
    targets = [x['output'] for x in rec['rows'] if x['verdict'] != 'OBJECT_MATCH']
    assert len(targets) == 66
    F = [x for x in csv.DictReader((l for l in open(FUNCS) if not l.startswith('#')), delimiter='\t')]
    entries = sorted(int(x['entry'], 16) for x in F)
    meta = {int(x['entry'], 16): x for x in F}
    img = P.Img()
    spc = M.original_names()
    rows = []
    for o in targets:
        p = os.path.join(RUN, o)
        ob = macho_obj.parse(open(p, 'rb').read())
        base = L.placements_from_image(img.img, p)
        d0 = L.compare(img.img, p, base, None, set(base))
        secs = {k: dict(placement=v['placement'], size=v['size']) for k, v in d0['sections'].items()}
        _, ext_def, und = M.obj_symbols(p)
        defs_not = [x for x in ext_def if x not in spc]
        und_not = [x for x in und if x not in spc]
        ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
        funcs, ranges = [], collections.Counter()
        covered = 0
        if ts:
            t = ts[0]
            for nms, lo, hi in M.obj_functions(ob, t):
                covered += hi - lo
                nm = [x for x in nms if img.img.symbol(x) is not None]
                amb = [x for x in nms if x in img.img.sym and len(img.img.sym[x]) > 1]
                if not nm:
                    ranges['ambiguous' if amb else 'no original name'] += hi - lo
                    funcs.append(dict(names=nms, range=[lo, hi], status='unresolved: ' + ('ambiguous name' if amb else 'no original name'), flags={}))
                    continue
                ranges['original name'] += hi - lo
                a = img.img.symbol(nm[0])
                try:
                    sym_ext = img.extent(a)
                except ValueError:
                    sym_ext = None
                m2e, j = m2_extent(entries, a)
                pl = dict(base)
                pl['__TEXT,__text'] = t['addr'] + (a - (t['addr'] + lo))
                d = L.compare(img.img, p, pl, None, set(pl))
                fl = [x for x in d['functions'] if x['section'] == P.TEXT and x['object_range'] == [lo, hi]]
                f = fl[0] if len(fl) == 1 else None
                funcs.append(dict(names=nms, name=nm[0], range=[lo, hi], size=hi - lo, original=a, symbol_extent=sym_ext, m2_extent=m2e,
                                  m2_verdict=meta[a]['verdict'] if j is not None else None, m2_cls=meta[a]['cls'] if j is not None else None,
                                  provisional=(j is not None and meta[a]['verdict'] != 'confirmed'),
                                  l1_verdict=f['verdict'] if f else None, byte_differences=f['byte_differences'] if f else None,
                                  refs_differ=f['refs_differ'] if f else None, refs_unverified=sorted(set(f['refs_unverified'])) if f else None,
                                  data_sections=f['data_sections'] if f else None, flags=function_flags(hi - lo, sym_ext, m2e, f)))
            assert covered == t['size'], (o, covered, t['size'])
        ofl = object_flags(funcs, defs_not, sum(1 for x in funcs if 'status' in x))
        rows.append(dict(object=o, object_verdict=d0['object_verdict'], object_reasons=d0['object_reasons'], sections=secs,
                         defined_not_in_original=defs_not, undefined_not_in_original=und_not,
                         text_size=ts[0]['size'] if ts else 0, ranges=dict(ranges), functions=funcs, flags=ofl))
    allf = [f for r in rows for f in r['functions'] if f['flags'].get('placed')]
    cand = [(r['object'], f['name'], f['size'], f['m2_extent'], f['provisional']) for r in rows for f in r['functions']
            if f['flags'].get('placed') and f['flags']['bytes_differ']]
    S = collections.OrderedDict()
    S['objects'] = len(rows)
    S['object_flags'] = {k: sum(1 for r in rows if r['flags'][k]) for k in ('code_bytes_differ', 'refs_only', 'inconclusive_only', 'unresolved_only', 'definitions_differ')}
    S['objects_with_unnamed_ranges'] = sum(1 for r in rows if r['flags']['unnamed_ranges'])
    S['range_bytes'] = dict(sum((collections.Counter(r['ranges']) for r in rows), collections.Counter()))
    S['functions_placed'] = len(allf)
    S['function_flags'] = {k: sum(1 for f in allf if f['flags'][k]) for k in ('bytes_differ', 'refs_differ', 'inconclusive', 'size_differs_symbol')}
    S['size_differs_m2'] = sum(1 for f in allf if f['flags']['size_differs_m2'])
    S['size_differs_symbol_but_m2_equal'] = sum(1 for f in allf if f['flags']['size_differs_symbol'] and f['flags']['size_differs_m2'] is False)
    S['provisional_m2'] = sum(1 for f in allf if f['provisional'])
    S['next_candidates'] = dict(m2_size_equal=sum(1 for c in cand if c[3] == c[2]), m2_size_differs=sum(1 for c in cand if c[3] is not None and c[3] != c[2]),
                                no_m2=sum(1 for c in cand if c[3] is None), total=len(cand))
    S['unresolved_ranges'] = sum(1 for r in rows for f in r['functions'] if 'status' in f)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=818, inputs={x: sha(x) for x in (REC, FUNCS, LIST, P.SYMS, P.IMG)},
                   objects_sha256={r['object']: sha(os.path.join(RUN, r['object'])) for r in rows},
                   tool=dict(path='10_tools/reconstruction/m5_sparc_triage.py', sha256=sha(os.path.join(here, 'm5_sparc_triage.py'))),
                   limits='inventory only; flags are independent; inconclusive means L1 could not decide; M2 extents from unconfirmed entries are provisional',
                   summary=S, candidates=cand, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
