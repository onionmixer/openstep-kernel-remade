#!/usr/bin/env python3
"""L1 comparison of a SPARC relocatable object against a linked image (plan 791, D182).

  l1_sparc.py --image IMG --obj X.o [--place SEG,SECT=ADDR ...] [--place-from-image] [--out RESULT.json]

The compare() flow follows l1_compare.py (result JSON of the same form) with SPARC relocation handling from
sparc_reloc.py.  Only the instruction bits of a relocation are masked; every other bit is compared.  Expected
value, with D = Delta(section), P = section holding the field, T = target section:
  VANILLA      F + S (extern), F + D(T) (local), F + D(sect of r_value) (scattered)
  HI22/LO10    V + S, V + D(T), V + D(sect of r_value); HI22 and LO10 are checked separately
  WDISP22/30   D_field + S - D(P), D_field + D(T) - D(P), scattered as local
A HI22/LO10 reference into a literal section is checked by content: the LO10 is joined with the HI22 that loads
its base register, and the two linked instructions give the address.  References without a known formula
(SECTDIFF family, PB_LA_PTR, R_ABS) are reported unverified.
"""
import argparse, hashlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_compare as C
import sparc_reloc as R

S_ZEROFILL = C.S_ZEROFILL
S_CSTRING, S_4BYTE, S_8BYTE, S_LITPTR = 2, 3, 4, 5
Image, key, sect_of = C.Image, C.key, C.sect_of
placements_from_image = C.placements_from_image


def is_lit(s):
    return (s['flags'] & 0xff) in (S_CSTRING, S_4BYTE, S_8BYTE, S_LITPTR)


def lit_check(img, obj, ob, T, target, U):
    """Content check of a reference to literal section T (object address target, linked address U)."""
    s = obj['sections'][T - 1]
    kind = s['flags'] & 0xff
    if kind in (S_4BYTE, S_8BYTE):
        n = 4 if kind == S_4BYTE else 8
        off = target - s['addr']
        if off < 0 or off + n > s['size']:
            return 'differs', 'literal target outside section'
        a = ob[s['offset'] + off:s['offset'] + off + n]
        b = img.read(U, n)
        if b is None:
            return 'differs', 'image value %#x not file-backed' % U
        return ('equal' if a == b else 'differs'), 'literal%d' % n
    return C.lit_check(img, obj, ob, T, target, U)


def placed_delta(obj_addr, v):
    """plan 793.8: a candidate residue v (image - object, modulo 2^32) as the delta that puts obj_addr at its image
    address in [0, 2^32); the x86 rule 'negative when v >= 2^31' fails for SPARC's image at 0xf0000000."""
    return (obj_addr + v) % (1 << 32) - obj_addr


def signed32(v):
    return (v + (1 << 31)) % (1 << 32) - (1 << 31)


def rd_of(insn):
    return (insn >> 25) & 31


def rs1_of(insn):
    return (insn >> 14) & 31


def target_section(obj, r, V):
    """(section index or None, 'extern' or 'local')"""
    if r['scattered']:
        return sect_of(obj, r['value']), 'scattered'
    if r['extern']:
        return None, 'extern'
    return r['symbolnum'], 'local'


def evaluate(img, obj, ob, delta, s, i, r, pair):
    """dict(a, w, mask, exp, why, used, t, lit): exp = expected value of the masked field, or None."""
    t = R.type_name(r)
    w = 1 << r['length']
    a = r['address']
    if w not in (1, 2, 4):
        raise R.RelocError('bad width')
    if a + w > s['size']:
        raise R.RelocError('field outside section')
    out = dict(a=a, w=w, t=t, mask=(1 << (8 * w)) - 1, exp=None, why='', used=[], lit=None)
    F = int.from_bytes(ob[s['offset'] + a:s['offset'] + a + w], 'big')
    dP = delta.get(s['index'])
    if t in R.UNSUPPORTED:
        out['why'] = 'unsupported relocation type %s' % t
        return out
    if t != 'VANILLA':
        if w != 4 or a % 4:
            raise R.RelocError('%s at %#x: not a word instruction field' % (t, a))
        out['mask'] = R.MASK[t]
    if t == 'VANILLA' and r['pcrel']:
        out['why'] = 'unsupported: pc-relative VANILLA'
        return out
    if t in ('WDISP22', 'WDISP30') and not r['pcrel']:
        raise R.RelocError('%s at %#x without pcrel' % (t, a))
    if t in ('HI22', 'LO10'):
        V = R.split_value(t, F, pair)
    elif t in ('WDISP22', 'WDISP30'):
        V = R.disp_of(t, F)
    else:
        V = F
    T, how = target_section(obj, r, V)
    if how == 'extern':
        name = obj['symbols'][r['symbolnum']]['name']
        S = img.symbol(name)
        how = 'extern'
        if S is None:
            S = img.abs_symbol(name)
            how = 'extern-abs'
        if S is None:
            out['why'] = 'symbol %s not in image' % name
            return out
        add = S
        out['why'] = '%s %s' % (how, name)
    else:
        if how == 'local' and T == 0:
            out['why'] = 'R_ABS local relocation'
            return out
        if T is None:
            out['why'] = 'scattered target unplaced'
            return out
        if is_lit(obj['sections'][T - 1]):
            out['lit'] = (T, V)
            out['why'] = 'literal'
            return out
        out['used'].append(T)
        if delta.get(T) is None:
            out['why'] = 'section %d unplaced' % T
            return out
        add = delta[T]
        out['why'] = '%s sect %d' % (how, T)
    if t in ('WDISP22', 'WDISP30'):
        f = R.disp_field(t, signed32(V + add - dP))      # plan 793.8: modular 32-bit displacement
        if f is None:
            out['why'] += ': displacement misaligned or out of range'
            return out
        out['exp'] = f
    elif t in ('HI22', 'LO10'):
        out['exp'] = R.split_field(t, V + add)
    else:
        out['exp'] = (V + add) % (1 << (8 * w))
    return out


def join_low(img, obj, ob, delta, s, items):
    """Join literal HI22/LO10 entries of placed section s: [(lo item, hi item, linked address U)]."""
    base = s['addr'] + delta[s['index']]
    hi = [x for x in items if x['t'] == 'HI22' and x['lit']]
    out = []
    for lo in items:
        if lo['t'] != 'LO10' or not lo['lit']:
            continue
        li = int.from_bytes(ob[s['offset'] + lo['a']:s['offset'] + lo['a'] + 4], 'big')
        best = None
        for h in hi:
            hw = int.from_bytes(ob[s['offset'] + h['a']:s['offset'] + h['a'] + 4], 'big')
            if h['lit'][0] == lo['lit'][0] and h['lit'][1] >> 10 == lo['lit'][1] >> 10 and h['a'] < lo['a'] and \
                    rd_of(hw) == rs1_of(li) and (best is None or h['a'] > best['a']):
                best = h
        if best is None:
            continue
        gh, gl = img.read(base + best['a'], 4), img.read(base + lo['a'], 4)
        if gh is None or gl is None:
            continue
        U = ((int.from_bytes(gh, 'big') & R.MASK['HI22']) << 10) | (int.from_bytes(gl, 'big') & R.MASK['LO10'])
        out.append((lo, best, U))
    return out


def infer(img, obj, ob, delta):
    """Candidates of Delta for unplaced sections from references in placed sections (VANILLA and joined HI22/LO10)."""
    cands = {}
    for s in obj['sections']:
        if delta.get(s['index']) is None or (s['flags'] & 0xff) == S_ZEROFILL:
            continue
        rows = []
        for i, r, pair in R.entries(s['relocs']):
            t = R.type_name(r)
            if t == 'VANILLA' and r['length'] == 2 and not r['pcrel'] and not (not r['scattered'] and r['extern']):
                F = int.from_bytes(ob[s['offset'] + r['address']:s['offset'] + r['address'] + 4], 'big')
                got = img.read(s['addr'] + delta[s['index']] + r['address'], 4)
                T = sect_of(obj, r['value']) if r['scattered'] else r['symbolnum']
                if got is None or not T or delta.get(T) is not None or is_lit(obj['sections'][T - 1]):
                    continue
                cands.setdefault(T, set()).add((int.from_bytes(got, 'big') - F) % (1 << 32))
            elif t in ('HI22', 'LO10') and not (not r['scattered'] and r['extern']):
                F = int.from_bytes(ob[s['offset'] + r['address']:s['offset'] + r['address'] + 4], 'big')
                V = R.split_value(t, F, pair)
                T = sect_of(obj, r['value']) if r['scattered'] else r['symbolnum']
                if T and delta.get(T) is None and not is_lit(obj['sections'][T - 1]):
                    rows.append(dict(a=r['address'], t=t, lit=(T, V)))
        for lo, h, U in join_low(img, obj, ob, delta, s, rows):
            cands.setdefault(lo['lit'][0], set()).add((U - lo['lit'][1]) % (1 << 32))
    return cands


def compare(img, objpath, placements, ranges=None, by_symbol=()):
    ob = open(objpath, 'rb').read()
    obj = macho_obj.parse(ob)
    R.require_sparc(obj, 'l1_sparc object')
    R.require_sparc(img.o, 'l1_sparc image')
    delta = {}
    status = {}
    for s in obj['sections']:
        if key(s) in placements and not is_lit(s):
            delta[s['index']] = placements[key(s)] - s['addr']
            status[s['index']] = 'given by symbol' if key(s) in by_symbol else 'given by user'
    for _ in range(len(obj['sections'])):
        added = False
        for T, vals in infer(img, obj, ob, delta).items():
            if len(vals) == 1:
                v = next(iter(vals))
                delta[T] = placed_delta(obj['sections'][T - 1]['addr'], v)      # plan 793.8
                status[T] = 'inferred'
                added = True
            else:
                status[T] = 'ambiguous %d candidates' % len(vals)
        if not added:
            break
    result = dict(object=objpath, sections={}, functions=[])
    sec_ok = {}
    for s in obj['sections']:
        k, idx = key(s), s['index']
        ent = dict(index=idx, placement=status.get(idx, 'unplaced'), size=s['size'])
        result['sections'][k] = ent
        zero = (s['flags'] & 0xff) == S_ZEROFILL
        if is_lit(s):
            ent['placement'] = 'literal (references checked by content)'
            sec_ok[idx] = 'literal'
            continue
        if delta.get(idx) is None:
            sec_ok[idx] = 'unverified'
            continue
        ent['address'] = s['addr'] + delta[idx]
        if zero:
            ent['bytes'] = 'zero-fill (not comparable)'
            sec_ok[idx] = 'placement-only' if status.get(idx) == 'given by symbol' else 'unverified'
            continue
        orig = img.read(s['addr'] + delta[idx], s['size'])
        if orig is None:
            ent['bytes'] = 'not file-backed in image'
            sec_ok[idx] = 'fail'
            continue
        maskb = [0] * s['size']
        items = [evaluate(img, obj, ob, delta, s, i, r, pair) for i, r, pair in R.entries(s['relocs'])]
        refs = []
        lit_result = {}
        for lo, h, U in join_low(img, obj, ob, delta, s, items):
            res, why = lit_check(img, obj, ob, lo['lit'][0], lo['lit'][1], U)
            lit_result[lo['a']] = (res, 'literal ' + why)
            old = lit_result.get(h['a'])
            if old is None or res == 'differs':
                lit_result[h['a']] = (res, 'literal ' + why)
        for x in items:
            a, w = x['a'], x['w']
            m = x['mask'].to_bytes(w, 'big')
            for j in range(w):
                maskb[a + j] |= m[j]
            got = int.from_bytes(orig[a:a + w], 'big')
            if x['lit']:
                if x['t'] == 'VANILLA':
                    if w != 4:
                        res, why = 'unverified', 'unsupported: narrow literal reference'
                    else:
                        res, why = lit_check(img, obj, ob, x['lit'][0], x['lit'][1], got)
                        why = 'literal ' + why
                else:
                    res, why = lit_result.get(a, ('unverified', 'literal without a joined HI22/LO10'))
            elif x['exp'] is None:
                res, why = 'unverified', x['why']
            else:
                res = 'equal' if x['exp'] == (got & x['mask']) else 'differs'
                why = x['why']
            refs.append(dict(address=a, width=w, type=x['t'], result=res, why=why, used=x['used'],
                             expected=x['exp'], image=got & x['mask']))
        objb = ob[s['offset']:s['offset'] + s['size']]
        diffs = [j for j in range(s['size']) if (objb[j] ^ orig[j]) & ~maskb[j] & 0xff]
        ent.update(byte_differences=len(diffs), first_differences=diffs[:8], references=len(refs),
                   refs_differ=sum(1 for x in refs if x['result'] == 'differs'),
                   refs_unverified=sum(1 for x in refs if x['result'] == 'unverified'))
        ent['literal_refs'] = sum(1 for x in refs if x['why'].startswith('literal') and x['result'] != 'unverified')
        ent['_refs'] = refs
        ent['_diffs'] = diffs
        sec_ok[idx] = 'fail' if diffs or ent['refs_differ'] else ('unverified' if ent['refs_unverified'] else 'ok')
        if status.get(idx) == 'inferred' and sec_ok[idx] == 'ok':
            ent['placement'] = 'inferred, verified by L1d'
    for s in obj['sections']:
        idx = s['index']
        if s['segname'] != '__TEXT' or delta.get(idx) is None or (s['flags'] & 0xff) == S_ZEROFILL:
            continue
        ent = result['sections'][key(s)]
        if '_refs' not in ent:
            continue
        syms = {}
        for y in obj['symbols']:
            if y['kind'] == 'SECT' and y['sect'] == idx and not y['stab']:
                syms.setdefault(y['value'] - s['addr'], []).append(y['name'])
        starts = sorted(syms)
        if not starts or starts[0] != 0:
            starts = [0] + starts
            syms.setdefault(0, ['<section start>'])
        for n, st in enumerate(starts):
            en = starts[n + 1] if n + 1 < len(starts) else s['size']
            rr = [x for x in ent['_refs'] if st <= x['address'] < en]
            dd = [x for x in ent['_diffs'] if st <= x < en]
            deps = set(u for x in rr for u in x['used'] if u is not None and u != idx)
            dep_state = {d: sec_ok.get(d, 'unverified') for d in deps}
            if dd or any(x['result'] == 'differs' for x in rr) or 'fail' in dep_state.values():
                verdict = 'DIFF'
            elif any(x['result'] == 'unverified' for x in rr) or 'unverified' in dep_state.values():
                verdict = 'MATCH_UNVERIFIED'
            else:
                verdict = 'MATCH'
            result['functions'].append(dict(names=syms[st], section=key(s), object_range=[st, en], diff_offsets=dd,
                                            ref_diff_offsets=[x['address'] for x in rr if x['result'] == 'differs'],
                                            image_range=[s['addr'] + delta[idx] + st, s['addr'] + delta[idx] + en],
                                            verdict=verdict, byte_differences=len(dd), refs=len(rr),
                                            refs_differ=sum(1 for x in rr if x['result'] == 'differs'),
                                            refs_unverified=[x['why'] for x in rr if x['result'] == 'unverified'],
                                            data_sections=dep_state))
    reasons = []
    for s in obj['sections']:
        if not s['size']:
            continue
        ent = result['sections'][key(s)]
        st = sec_ok.get(s['index'])
        if st not in ('ok', 'placement-only', 'literal'):
            reasons.append('%s: %s' % (key(s), st))
        if ent.get('refs_differ') or ent.get('refs_unverified'):
            reasons.append('%s: %s refs differ, %s unverified' % (key(s), ent.get('refs_differ'), ent.get('refs_unverified')))
    result['object_verdict'] = 'OBJECT_MATCH' if not reasons else 'NOT_MATCH'
    result['object_reasons'] = reasons
    for ent in result['sections'].values():
        ent.pop('_refs', None)
        ent.pop('_diffs', None)
    result['placements'] = {key(s): (s['addr'] + delta[s['index']] if delta.get(s['index']) is not None else None) for s in obj['sections']}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', required=True)
    ap.add_argument('--obj', required=True)
    ap.add_argument('--place', action='append', default=[])
    ap.add_argument('--place-from-image', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    img = Image(a.image)
    pl = placements_from_image(img, a.obj) if a.place_from_image else {}
    by_symbol = set(pl)
    for p in a.place:
        k, v = p.split('=')
        pl[k] = int(v, 0)
        by_symbol.discard(k)
    r = compare(img, a.obj, pl, None, by_symbol)
    r['inputs'] = {x: hashlib.sha256(open(x, 'rb').read()).hexdigest() for x in (a.image, a.obj)}
    if a.out:
        open(a.out, 'w').write(json.dumps(r, indent=1) + '\n')
    for f in r['functions']:
        print('%-18s %-28s %s' % (f['verdict'], ','.join(f['names']), f['section']))
    print('object:', r['object_verdict'], r['object_reasons'][:6])


if __name__ == '__main__':
    main()
