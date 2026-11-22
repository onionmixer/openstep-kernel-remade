#!/usr/bin/env python3
"""m5_sparc_insn.py -- plan 820 (M5-SPARC-3): instruction-level descriptive classification of the 70 SPARC functions
with raw byte differences (plan 818 candidates).  Object and original words are decoded with sparc_disasm (plan 819),
jump tables are detached (M2 tables / object __text VANILLA runs), the remaining instruction sequences are aligned on
the underlying instruction with difflib (descriptive, not a proof of correspondence), and every aligned pair gets bit,
relocation, branch-target, delay-slot and pattern results.  No cause judgement.  Read-only apart from the record.

  python3 10_tools/reconstruction/m5_sparc_insn.py RECORD.json
"""
import sys, os, json, struct, hashlib, difflib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import sparc_reloc as R
import sparc_disasm as D
import l1_sparc as L

TRIAGE = '09_validation/reconstruction/m5-sparc-triage-20261113.json'
BOUND = '09_validation/reconstruction/m2-sparc-boundaries-20261113.json'
DISASM = '09_validation/reconstruction/m5-sparc-disasm-20261113.json'
RUN = '08_build/runs/m3p815-cc/out'
IMG = '03_original/sparc/binaries/mach_kernel'
OP3_MASK = 0x3f << 19
LOAD_SIGN = {(1, 9), (9, 1), (2, 0xa), (0xa, 2)}      # ldub<->ldsb, lduh<->ldsh
REGS = {'rd', 'rs1', 'rs2'}


# ---- pure parts (tested by test_m5_sparc_insn.py) ----
def active_fields(d):
    """fields that carry meaning for the word's format (overlapping decoder fields are not all active)."""
    if d['op'] == 1:
        return {'op', 'disp30'}
    if d['op'] == 0:
        return {'op', 'op2', 'cond', 'a', 'disp22'} if d['op2'] in (2, 6) else {'op', 'op2', 'rd', 'imm22'}
    s = {'op', 'op3', 'rd', 'rs1', 'i'}
    s.add('simm13' if d['i'] else 'rs2')
    if d['op'] == 3 and not d['i'] and 0x10 <= d['op3'] < 0x20:
        s.add('asi')
    return s


def field_diff(x, y):
    """(active fields that differ, reserved bits differ)."""
    act = active_fields(x) | active_fields(y)
    diff = {k for k in act if x.get(k) != y.get(k)}
    res = False
    if x['op'] >= 2 and y['op'] >= 2 and not x['i'] and not y['i'] and 'asi' not in act:
        res = x['bits12_5'] != y['bits12_5']
    return diff, res


def has_slot(d):
    """the word owns a delay slot (call, Bicc/FBfcc, jmpl incl. ret/retl/jmp, rett)."""
    return d['op'] == 1 or (d['op'] == 0 and d['op2'] in (2, 6)) or (d['op'] == 2 and d['op3'] in (0x38, 0x39))


def is_restore_plain(d):
    return d['op'] == 2 and d['op3'] == 0x3d and d['rd'] == 0 and d['rs1'] == 0 and \
        ((d['i'] and d['simm13'] == 0) or (not d['i'] and d['rs2'] == 0))


def is_restore_out(d):
    return d['op'] == 2 and d['op3'] == 0x3d and d['rs1'] == 0 and not d['i'] and d['rs2'] == d['rd'] and 8 <= d['rd'] <= 13


def pattern(x, y, mask=0):
    """P3 > P1 > P2 > P4 > P5 > P6 > other for a pair whose bits outside mask differ; mask = relocation field bits."""
    xw, yw = x['word'], y['word']
    if (xw ^ yw) & ~mask & 0xffffffff == 0:
        return None
    diff, res = field_diff(x, y)
    if (is_restore_plain(x) and is_restore_out(y)) or (is_restore_out(x) and is_restore_plain(y)):
        return 'P3'
    if x['op'] == y['op'] == 2 and x['op3'] == y['op3'] and not x['i'] and not y['i'] and x['rd'] == y['rd'] \
            and x['rs1'] != x['rs2'] and x['rs1'] == y['rs2'] and x['rs2'] == y['rs1'] and not res:
        return 'P1'
    if x['op'] == y['op'] == 3 and (x['op3'], y['op3']) in LOAD_SIGN and (xw ^ yw) & ~mask & ~OP3_MASK & 0xffffffff == 0:
        return 'P2'
    if x['op'] == y['op'] == 0 and x['op2'] == y['op2'] == 2 and x['cond'] != y['cond'] and x['a'] == y['a']:
        return 'P4'
    if not mask and diff and diff <= {'simm13', 'imm22'} and not res:
        return 'P5'
    if diff and diff <= REGS and not res:
        return 'P6'
    return 'other'


def target_state(imap, obj_target, orig_target):
    if obj_target not in imap:
        return 'unmapped'
    return 'agree' if imap[obj_target] == orig_target else 'disagree'


def runs(addrs):
    """consecutive word runs [(start, n)] of a sorted address list."""
    out = []
    for a in sorted(addrs):
        if out and out[-1][0] + 4 * out[-1][1] == a:
            out[-1][1] += 1
        else:
            out.append([a, 1])
    return [tuple(x) for x in out]


def group(opcodes):
    """G0 no unaligned block; G1 only equal-length replace blocks; G2 otherwise."""
    bl = [(t, i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in opcodes if t != 'equal']
    if not bl:
        return 'G0'
    if all(t == 'replace' and n == m for t, n, m in bl):
        return 'G1'
    return 'G2'


def pair_tables(oruns, gtabs, ow, gw, imap):
    """k-th object VANILLA run <-> k-th original M2 table; entries by ordinal (object target mapped through imap)."""
    tabres, tmap = [], {}
    paired = len(oruns) == len(gtabs)
    for k in range(max(len(oruns), len(gtabs))):
        ot = oruns[k] if k < len(oruns) else None
        gt = gtabs[k] if k < len(gtabs) else None
        ent = []
        if paired:
            tmap[ot[0]] = gt[0]
            for q in range(max(ot[1], gt[1])):
                if q >= ot[1] or q >= gt[1]:
                    ent.append(dict(ordinal=q, state='extra ' + ('original' if q >= ot[1] else 'object')))
                    continue
                tgt, gv = ow[ot[0] + 4 * q], gw[gt[0] + 4 * q]
                ent.append(dict(ordinal=q, object_target=hex(tgt), original=hex(gv), state=target_state(imap, tgt, gv)))
        tabres.append(dict(object=[hex(ot[0]), ot[1]] if ot else None, original=[hex(gt[0]), gt[1]] if gt else None,
                           paired=paired, entries=ent))
    return tabres, tmap


def own_text_expected(t, F, pair, site_obj, site_orig, map_target):
    """expected masked field of a local relocation into the object's own __text: the object target and the site are
    mapped separately (a single delta for both would cancel the shift, plan 820.6).  (field or None, why)"""
    V = R.split_value(t, F, pair) if t in ('HI22', 'LO10') else site_obj + R.disp_of(t, F)
    m, why = map_target(V)
    if m is None:
        return None, why
    exp = R.split_field(t, m) if t in ('HI22', 'LO10') else R.disp_field(t, L.signed32(m - site_orig))
    if exp is None:
        return None, 'displacement misaligned or out of range'
    return exp, why


def key_of(d, printed=False):
    """alignment key: the underlying instruction (plan 820.7: the printed alias depends on unlinked relocation fields,
    e.g. object 'or %o1,0,%o1' prints 'mov' where the linked 'or 0x1c8,%o1,%o1' prints 'or'); printed=True gives the
    plan 820.2-3 key, kept for comparison."""
    if printed:
        t = d['text'].split('\t')[0]
        return '.long' if t.startswith('.long') else t
    return '.long' if d.get('otool_long') else d['base']


# ---- file parts ----
def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


class Orig:
    def __init__(self):
        self.img = open(IMG, 'rb').read()
        o = macho_obj.parse(self.img)
        self.t = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
        self.L = L.Image(IMG)

    def word(self, a):
        k = a - self.t['addr'] + self.t['offset']
        return struct.unpack('>I', self.img[k:k + 4])[0]


def own_text(ob, s, r):
    if r['scattered']:
        return L.sect_of(ob, r['value']) == s['index']
    return not r['extern'] and r['symbolnum'] == s['index']


def is_literal(ob, r):
    T = L.sect_of(ob, r['value']) if r['scattered'] else (None if r['extern'] else r['symbolnum'])
    return bool(T) and L.is_lit(ob['sections'][T - 1])


def function(G, obj, f, unverified_forms, tables, printed=False):
    lo, hi = f['range']
    A = f['original']
    E = f['m2_extent']
    p = os.path.join(RUN, obj)
    data = open(p, 'rb').read()
    ob = macho_obj.parse(data)
    s = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
    base = s['addr']
    ents = {}
    for _, r, pr in R.entries(s['relocs']):
        ents.setdefault(r['address'], []).append((r, pr, R.type_name(r)))
    ow = {base + a: struct.unpack('>I', data[s['offset'] + a:s['offset'] + a + 4])[0] for a in range(lo, hi, 4)}
    gw = {a: G.word(a) for a in range(A, A + E, 4)}
    od = {a: D.decode(w, a) for a, w in ow.items()}
    gd = {a: D.decode(w, a) for a, w in gw.items()}
    # placements (plan 820.2-6): symbol placements are fixed, L1 inference is provisional
    pl = L.placements_from_image(G.L, p)
    pl['__TEXT,__text'] = A - lo          # section start in the image when the function starts at its original address
    c = L.compare(G.L, p, pl, None, set(pl))
    by_sym = set(L.placements_from_image(G.L, p))
    delta, pstate = {}, {}
    for x in ob['sections']:
        k = L.key(x)
        v = c['placements'].get(k)
        if v is not None:
            delta[x['index']] = v - x['addr']
            pstate[x['index']] = 'fixed' if k in by_sym else 'provisional'
    # tables
    tab_o = [a for a in range(lo, hi, 4) if any(t == 'VANILLA' and r['length'] == 2 and not r['pcrel'] and own_text(ob, s, r)
                                               for r, _, t in ents.get(a, []))]
    oruns = runs([base + a for a in tab_o])
    gtabs = sorted((int(x['start'], 16), x['words']) for x in tables if A <= int(x['start'], 16) < A + E)
    tw_o = {st + 4 * k for st, n in oruns for k in range(n)}
    tw_g = {st + 4 * k for st, n in gtabs for k in range(n)}
    oa = [a for a in sorted(ow) if a not in tw_o]
    ga = [a for a in sorted(gw) if a not in tw_g]
    sm = difflib.SequenceMatcher(None, [key_of(od[a], printed) for a in oa], [key_of(gd[a], printed) for a in ga], autojunk=False)
    ops = sm.get_opcodes()
    imap = {}
    blocks = []
    for t, i1, i2, j1, j2 in ops:
        if t == 'equal':
            for q in range(i2 - i1):
                imap[oa[i1 + q]] = ga[j1 + q]
        else:
            blocks.append(dict(tag=t, object=[[hex(a), od[a]['text']] for a in oa[i1:i2]], original=[[hex(a), gd[a]['text']] for a in ga[j1:j2]]))
    tabres, tmap = pair_tables(oruns, gtabs, ow, gw, imap)
    # object symbols of own __text (for targets outside the function)
    osym = {}
    for y in ob['symbols']:
        if y['kind'] == 'SECT' and y['sect'] == s['index'] and not y['stab']:
            osym.setdefault(y['value'], []).append(y['name'])

    def map_target(v):
        if base + lo <= v < base + hi:
            if v in imap:
                return imap[v], 'instruction map'
            if v in tmap:
                return tmap[v], 'table map'
            return None, 'inside function, not aligned'
        gv = sorted(set(G.L.symbol(n) for n in osym.get(v, []) if G.L.symbol(n) is not None))
        if len(gv) == 1:
            return gv[0], 'symbol ' + osym[v][0]
        return None, 'no single image symbol at object target %#x' % v

    # delay slots on the physical sequences
    oslot = {a + 4: a for a in ow if has_slot(od[a]) and a + 4 in ow}
    gslot = {a + 4: a for a in gw if has_slot(gd[a]) and a + 4 in gw}
    pairs = []
    lits = 0
    for a in sorted(imap):
        g = imap[a]
        x, y = od[a], gd[g]
        mask = 0
        rel = []
        for r, pr, t in ents.get(a - base, []):
            if t in R.MASK:
                mask |= R.MASK[t]
            if is_literal(ob, r):
                lits += 1
                rel.append(dict(type=t, state='unverified', why='literal'))
                continue
            if t == 'VANILLA':
                rel.append(dict(type=t, state='unverified', why='VANILLA in an instruction stream'))
                mask = 0xffffffff
                continue
            F = x['word']
            got = y['word'] & R.MASK[t]
            if not r['scattered'] and r['extern']:
                dl = dict(delta)
                dl[s['index']] = g - a
                e = L.evaluate(G.L, ob, data, dl, s, None, r, pr)
                if e['exp'] is None:
                    rel.append(dict(type=t, state='unverified', why=e['why']))
                else:
                    rel.append(dict(type=t, state='equal' if e['exp'] == got else 'differs', why=e['why'], expected=e['exp'], original=got))
                continue
            if own_text(ob, s, r):
                exp, why = own_text_expected(t, F, pr, a, g, map_target)
                if exp is None:
                    rel.append(dict(type=t, state='unverified', why='own __text: ' + why))
                    continue
                rel.append(dict(type=t, state='equal' if exp == got else 'differs', why='own __text: ' + why, expected=exp, original=got))
                continue
            dl = dict(delta)
            dl[s['index']] = g - a
            e = L.evaluate(G.L, ob, data, dl, s, None, r, pr)
            used = [u for u in e['used'] if u != s['index']]
            prov = any(pstate.get(u) != 'fixed' for u in used)
            if e['exp'] is None:
                rel.append(dict(type=t, state='unverified', why=e['why']))
            else:
                st = 'equal' if e['exp'] == got else 'differs'
                rel.append(dict(type=t, state=('provisional ' + st) if prov else st, why=e['why'], expected=e['exp'], original=got))
        outside_equal = (x['word'] ^ y['word']) & ~mask & 0xffffffff == 0
        rec = dict(object=hex(a), original=hex(g), object_word='0x%08x' % x['word'], original_word='0x%08x' % y['word'],
                   object_text=x['text'], original_text=y['text'], bits_outside_relocation_equal=outside_equal, relocations=rel)
        if (a - base) in unverified_forms:
            rec['object_text_unverified'] = True
        diff, res = field_diff(x, y)
        if not outside_equal:
            rec['active_fields_differ'] = sorted(diff)
            rec['reserved_bits_differ'] = res
            rec['pattern'] = pattern(x, y, mask)
        if x['op'] == y['op'] == 0 and x['op2'] in (2, 6) and y['op2'] in (2, 6) and not rel:
            rec['branch_target'] = target_state(imap, x['target'], y['target'])
        elif x['op'] == y['op'] == 1 and not rel:
            m, why = map_target(x['target'])
            rec['branch_target'] = 'unmapped' if m is None else ('agree' if m == y['target'] else 'disagree')
        so, sg = oslot.get(a), gslot.get(g)
        if so is not None or sg is not None:
            rec['slot'] = dict(object_owner=hex(so) if so is not None else None, original_owner=hex(sg) if sg is not None else None,
                               owners_aligned=(so is not None and sg is not None and imap.get(so) == sg),
                               annul=[od[so]['a'] if so is not None and od[so]['op'] == 0 else None,
                                      gd[sg]['a'] if sg is not None and gd[sg]['op'] == 0 else None])
        pairs.append(rec)
    # 1:1 replace patterns
    repl = []
    for t, i1, i2, j1, j2 in ops:
        if t == 'replace' and i2 - i1 == 1 and j2 - j1 == 1:
            a, g = oa[i1], ga[j1]
            mask = 0
            for r, pr, ty in ents.get(a - base, []):
                mask |= R.MASK.get(ty, 0xffffffff if ty == 'VANILLA' else 0)
            pt = pattern(od[a], gd[g], mask)
            rr = dict(object=hex(a), original=hex(g), object_text=od[a]['text'], original_text=gd[g]['text'], pattern=pt,
                      relocated=bool(ents.get(a - base)))
            if od[a]['op'] == gd[g]['op'] == 0 and od[a]['op2'] in (2, 6) and gd[g]['op2'] in (2, 6) and not ents.get(a - base):
                rr['branch_target'] = target_state(imap, od[a]['target'], gd[g]['target'])
            repl.append(rr)
    nb_o = sum(i2 - i1 for t, i1, i2, j1, j2 in ops if t != 'equal')
    nb_g = sum(j2 - j1 for t, i1, i2, j1, j2 in ops if t != 'equal')
    assert len(tw_o) + len(imap) + nb_o == len(ow) and len(tw_g) + len(imap) + nb_g == len(gw)
    pos = None
    if hi - lo == E:
        pos = 0
        for k in range(0, E, 4):
            m = 0
            for r, pr, ty in ents.get(lo + k, []):
                m |= R.MASK.get(ty, 0xffffffff if ty == 'VANILLA' else 0)
            pos += (ow[base + lo + k] ^ gw[A + k]) & ~m & 0xffffffff == 0
    cnt = collections.Counter()
    for x in pairs:
        cnt['pairs'] += 1
        cnt['bits_equal' if x['bits_outside_relocation_equal'] else 'bits_differ'] += 1
        for r in x['relocations']:
            cnt['reloc ' + r['state']] += 1
        if 'branch_target' in x:
            cnt['branch ' + x['branch_target']] += 1
        if x.get('pattern'):
            cnt['pattern ' + x['pattern']] += 1
        if 'slot' in x:
            sl = x['slot']
            cnt['slot ' + ('both, owners aligned' if sl['owners_aligned'] else 'both, owners not aligned'
                           if sl['object_owner'] and sl['original_owner'] else 'one side only')] += 1
        if x.get('object_text_unverified'):
            cnt['object text unverified'] += 1
    for x in repl:
        cnt['replace1 ' + (x['pattern'] or 'none')] += 1
    for tb in tabres:
        for e in tb['entries']:
            cnt['table entry ' + e['state']] += 1
        if not tb['paired']:
            cnt['table unpaired'] += 1
    return dict(object=obj, name=f['name'], object_range=[lo, hi], original=hex(A), m2_extent=E, size=hi - lo,
                group=group(ops), blocks_by_tag=dict(collections.Counter(b['tag'] for b in blocks)),
                unaligned_words=dict(object=nb_o, original=nb_g), table_words=dict(object=len(tw_o), original=len(tw_g)),
                position_equal_words=pos, counts=dict(sorted(cnt.items())), literal_relocations=lits,
                provisional_sections=sorted(k for k, v in pstate.items() if v != 'fixed'),
                tables=tabres, blocks=blocks, replace_1to1=repl, pairs=pairs)


def main(out):
    T = json.load(open(TRIAGE))
    B = json.load(open(BOUND))
    DS = json.load(open(DISASM))
    uv = collections.defaultdict(set)
    for u in DS['object_unverified']:
        for x in u['rows']:
            uv[x['object']].add(x['offset'])
    fn = {(r['object'], f['name']): f for r in T['rows'] for f in r['functions'] if 'name' in f}
    G = Orig()
    rows = []
    for obj, name, size, m2e, prov in T['candidates']:
        f = fn[(obj, name)]
        assert f['m2_extent'] == m2e and not prov
        rows.append(function(G, obj, f, uv[obj], B['tables']))
    assert len(rows) == 70
    cmp = collections.Counter()
    for obj, name, size, m2e, prov in T['candidates']:       # the printed-mnemonic key of plan 820.2-3, summary only
        q = function(G, obj, fn[(obj, name)], uv[obj], B['tables'], printed=True)
        cmp.update(q['counts'])
        cmp['group ' + q['group']] += 1
        cmp['unaligned object words'] += q['unaligned_words']['object']
        cmp['unaligned original words'] += q['unaligned_words']['original']
    S = collections.OrderedDict()
    S['functions'] = len(rows)
    S['objects'] = len(set(r['object'] for r in rows))
    S['groups'] = dict(collections.Counter(r['group'] for r in rows))
    S['words'] = dict(object=sum(r['size'] for r in rows) // 4, original=sum(r['m2_extent'] for r in rows) // 4)
    S['table_words'] = dict(object=sum(r['table_words']['object'] for r in rows), original=sum(r['table_words']['original'] for r in rows))
    S['unaligned_words'] = dict(object=sum(r['unaligned_words']['object'] for r in rows), original=sum(r['unaligned_words']['original'] for r in rows))
    tot = collections.Counter()
    for r in rows:
        tot.update(r['counts'])
    S['counts'] = dict(sorted(tot.items()))
    S['literal_relocations'] = sum(r['literal_relocations'] for r in rows)
    assert S['literal_relocations'] == 0
    S['functions_with_provisional_sections'] = sum(1 for r in rows if r['provisional_sections'])
    S['printed_key_comparison'] = dict(sorted(cmp.items()))
    S['by_function'] = {r['name']: dict(group=r['group'], counts=r['counts']) for r in rows}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=820, inputs={x: sha(x) for x in (TRIAGE, BOUND, DISASM, IMG)},
                   objects_sha256={o: sha(os.path.join(RUN, o)) for o in sorted(set(r['object'] for r in rows))},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_insn.py', 'sparc_disasm.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='descriptive classification; the mnemonic alignment is one deterministic description, not a proof of '
                          'correspondence; unverified, provisional and unmapped are neither equal nor different; patterns are not causes',
                   summary=S, functions=rows), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'by_function'}, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
