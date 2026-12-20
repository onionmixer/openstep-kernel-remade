#!/usr/bin/env python3
"""m4_sparc_fpar.py -- plan 1040 (M4-SPARC-108, D378): byte probe of group F1 of the plan 1038 survey: [0xf00ab068, 0xf00ad5b0) 9,544 B, the 14 functions
of the SPARC floating point simulator that add, compare, divide, multiply, take square roots and decode, five of them unnamed; __data [0xf011c138,
0xf011c158), one SCCS text without a user (its owner is an inference); no __bss, no COMMON symbol; six switch tables, 95 words.  The candidate has
three parts (scratch/p1040/iter/pNN/parts/): H the head, B1 the 14 functions and the SCCS text, B2 the 27 functions of group F2, byte for byte those of
plan 1039 p02.  Two units: fpu_arith = H + B1 (form F1) and fpu_sim = H + B1 + B2 (form F, [0xf00ab068, 0xf00aed50), 119 table words), added at
src/machdep/sparc/ to a copy of m3p1037-stage and compiled with the SPARC line of the x86 G1X machdep.c line with the source moved there (-M and
compile each), one run m4p1040-sparc-pNN.  The gates are those of plan 1039 with the data gate of plan 1036; each unit is judged alone; only
'supported' (OBJECT_MATCH) passes, and the probe passes with form F1.  07 unchanged; SPARC only; nothing is accepted here; file, structure, field,
macro, static and variable names are provisional, and the bytes do not decide the file division.
  python3 10_tools/reconstruction/m4_sparc_fpar.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
import sparc_reloc as R
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p1037-stage'
BASE_SHA = '1c0c6247876357f0403c9c2cd92ad63db20d2ab28acecffb441f206f58fb86f7'   # = the plan 1037 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p1018/tools-post.txt'
REC1037 = ('09_validation/reconstruction/m4-sparc-autoconf-adopt-20261220.json', '084ec59e')
MAX_ITER = 30                                       # plan 1040.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
RANGES = collections.OrderedDict([('B1', (0xf00ab068, 0xf00ad5b0)), ('B2', (0xf00ad5b0, 0xf00aed50))])
SCCS = (0xf011c138, b'@(#)div.c 1.11 92/07/21 SMI\0' + b'\0' * 4)                         # the text and the fill up to the next datum
PINNED_B2 = ('scratch/p1039/iter/p02/parts/G.body', '/*\n * Does an overflow give')          # B2 = a newline and this file from this mark on
IMAGE_LO, IMAGE_HI = 0xf0000000, 0xf0160000          # the kernel image (checked by original_ok)
CONST_SETHI = {0xf00aed20: 0xf0000000}              # _read_iureg: the kernel addresses (checked by original_ok)
UNNAMED = collections.OrderedDict([                  # provisional names of the static functions
    (0xf00ab068, '_fsi_addmag'), (0xf00ab218, '_fsi_submag'), (0xf00ac318, '_fsi_fpop'), (0xf00acb40, '_fsi_fbranch'), (0xf00acd30, '_fsi_fmem'),
    (0xf00ad5b0, '_fsi_toinf'), (0xf00ad5f8, '_fsi_round'), (0xf00ad718, '_fsi_packint'), (0xf00ad810, '_fsi_packsingle'), (0xf00adabc, '_fsi_packdouble'),
    (0xf00add98, '_fsi_packext'), (0xf00ae27c, '_fsi_unpackint'), (0xf00ae504, '_fsi_unpackext')])
CALLED = {'_fsi_addmag': ['__fp_add', '__fp_sub'], '_fsi_submag': ['__fp_add', '__fp_sub'], '_fsi_fpop': ['_fp_emulator', '_fpu_simulator'],
          '_fsi_fbranch': ['__fp_iu_simulator'], '_fsi_fmem': ['__fp_iu_simulator'], '_fsi_toinf': ['_fsi_packdouble', '_fsi_packext', '_fsi_packsingle'], '_fsi_round': ['__fp_pack'] + ['_fsi_packdouble'] * 2 + ['_fsi_packext'] * 2 +
          ['_fsi_packint'] + ['_fsi_packsingle'] * 2, '_fsi_packint': ['__fp_pack'], '_fsi_packsingle': ['__fp_pack'] * 2, '_fsi_packdouble': ['__fp_pack'] * 2,
          '_fsi_packext': ['__fp_pack'], '_fsi_unpackint': ['__fp_unpack'], '_fsi_unpackext': ['__fp_unpack']}      # the calls, one entry each
TABLES = collections.OrderedDict([                   # function: (place, the target of every value 0..n); offsets from the function
    ('__fp_div', (240, [264, 304, 264, 360, 1428, 1428])), ('__fp_sqrt', (112, [1548, 156, 136, 196, 1548, 1548])),
    ('_fsi_fpop', (108, [320, 412, 364] + [1412] * 7 + [1100] + [1412] * 5 + [472, 556, 640, 828, 912, 984] + [1412] * 4 + [724] * 2 + [1412] * 21 +
                   [1244, 1300, 1356, 1180])),
    ('_fsi_fbranch', (64, [128, 316, 180, 188, 136, 220, 144, 152, 360, 168, 248, 260, 328, 292, 336, 344])),
    ('_fsi_fmem', (236, [268, 312, 620, 352, 460, 484, 620, 520])), ('__fp_mul', (172, [1396, 232, 196, 256, 1396, 1396])),
    ('_fsi_packint', (40, [64, 72, 188, 240, 188, 188])), ('_fsi_packsingle', (68, [92, 220, 116, 676, 144, 144])),
    ('_fsi_packdouble', (68, [92, 232, 124, 724, 156, 156])), ('_fsi_packext', (68, [92, 176, 108, 592, 144, 144]))])
JT = [(n, o, len(t)) for n, (o, t) in TABLES.items()]
UNDEFINED = dict(                                    # exactly the undefined names of each unit (plan 1040.1)
    fpu_arith=['__fp_pack', '__fp_pack_word', '__fp_read_pfreg', '__fp_read_vfreg', '__fp_read_word', '__fp_unpack', '__fp_unpack_word', '__fp_write_pfreg',
               '__fp_write_vfreg', '__fp_write_word', '_fpu_add3wc', '_fpu_cmpli', '_fpu_error_nan', '_fpu_neg2wc', '_fpu_normalize', '_fpu_rightshift',
               '_fpu_set_exception', '_fpu_sub3wc', '_read_iureg'],
    fpu_sim=['__fp_read_pfreg', '__fp_write_pfreg', '_fubyte', '_fuword', '_suword'])
LO_B1 = [2012, 3320, 4872, 6416, 6428, 6496, 6508, 6916, 7584, 8292]                      # the original instructions with the low part of an address
LO_SITES = dict(fpu_arith=LO_B1, fpu_sim=LO_B1 + [9544 + o for o in (380, 656, 1340, 2072)])


def _seq(a0, pairs):
    out, a = [], a0
    for n, s in pairs:
        out.append((n, a, s))
        a += s
    return out


BODY = collections.OrderedDict([
    ('B1', dict(funcs=_seq(0xf00ab068, [
        ('_fsi_addmag', 432), ('_fsi_submag', 916), ('__fp_add', 64), ('__fp_sub', 88), ('__fp_compare', 292), ('__fp_div', 1436), ('__fp_sqrt', 1556),
        ('_fsi_fpop', 1616), ('_fpu_simulator', 60), ('_fp_emulator', 412), ('_fsi_fbranch', 496), ('_fsi_fmem', 668), ('__fp_iu_simulator', 104),
        ('__fp_mul', 1404)]), local_text=list(UNNAMED.values())[:5],
        data=dict(addr=SCCS[0], orig=32, dmin=28, defs=[], locals=[0], relocs=[], strings=[0], ends=[]), bss=None)),
    ('B2', dict(funcs=_seq(0xf00ad5b0, [
        ('_fsi_toinf', 72), ('_fsi_round', 288), ('_fsi_packint', 248), ('_fsi_packsingle', 684), ('_fsi_packdouble', 732),
        ('_fsi_packext', 600), ('__fp_pack', 620), ('__fp_pack_word', 32), ('_fsi_unpackint', 108), ('_unpacksingle', 256),
        ('_unpackdouble', 284), ('_fsi_unpackext', 284), ('__fp_unpack', 352), ('__fp_unpack_word', 32), ('__fp_read_vfreg', 28),
        ('__fp_write_vfreg', 28), ('_fpu_normalize', 392), ('_fpu_rightshift', 356), ('_fpu_set_exception', 32), ('_fpu_error_nan', 56),
        ('_fpu_add3wc', 56), ('_fpu_sub3wc', 56), ('_fpu_neg2wc', 52), ('_fpu_cmpli', 92), ('__fp_read_word', 100),
        ('__fp_write_word', 72), ('_read_iureg', 136),
        ]), local_text=list(UNNAMED.values())[5:], data=None, bss=None)),
])
OWN_COMMONS = dict(B1={}, B2={})                      # no COMMON symbol
UNITS = collections.OrderedDict([('fpu_arith', ('F1', ['B1'])), ('fpu_sim', ('F', ['B1', 'B2']))])      # name: (key, bodies)
PARTS = ['H', 'B1', 'B2']                            # a unit's text = H and its bodies
FORMS = collections.OrderedDict([('F1', ['fpu_arith']), ('F', ['fpu_sim'])])
HEADER_COMMONS = {}                                  # no COMMON symbol may come from a header
BSS_ONLY = ['__DATA,__bss: unverified']
BSS_STATUS = 'text and data supported, bss unverified'
OK_STATUS = {u: ('supported',) for u in UNITS}      # plan 1040.2
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size', 'local_data', 'bss_local_order', 'text_vanilla_other', 'text_ref_problems')    # diagnostics, not gates


def spec(unit):
    """the unit's specification from its bodies: funcs, local_text, data (addr, orig, size range, defs, relocs, strings; offsets from the
    unit's data start) from the bodies that have data only (the original places; only the last data body's tail
    may be short; None when no body has data), bss (at most one body has one), jt (object offsets of the jump-table words)."""
    key, bodies = UNITS[unit]
    B = [BODY[b] for b in bodies]
    funcs = [f for b in B for f in b['funcs']]
    assert MDC.contiguous(funcs)
    ds = [b['data'] for b in B if b['data'] is not None]
    data = None
    if ds:
        assert all(ds[k]['addr'] + ds[k]['orig'] == ds[k + 1]['addr'] for k in range(len(ds) - 1))
        a0 = ds[0]['addr']
        orig = sum(d['orig'] for d in ds)
        data = dict(addr=a0, orig=orig, size=(orig - ds[-1]['orig'] + ds[-1]['dmin'], orig),
                    defs=sorted((n, True, d['addr'] - a0 + o) for d in ds for n, o in d['defs']),
                    locals=sorted(d['addr'] - a0 + o for d in ds for o in d['locals']),
                    relocs=sorted(d['addr'] - a0 + o for d in ds for o in d['relocs']),
                    strings=sorted(d['addr'] - a0 + o for d in ds for o in d['strings']),
                    ends=sorted(d['addr'] - a0 + o for d in ds for o in d['ends']))
    at = {n: a - funcs[0][1] for n, a, z in funcs}
    jt = sorted(at[n] + o + 4 * k for n, o, w in JT if n in at for k in range(w))
    bs = [b['bss'] for b in B if b['bss'] is not None]
    assert len(bs) <= 1
    return dict(key=key, bodies=bodies, funcs=funcs, local_text=[n for b in B for n in b['local_text']], data=data, jt=jt, bss=bs[0] if bs else None)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p1040-%s-stage' % vid(nn)
rid = lambda nn: 'm4p1040-sparc-%s' % vid(nn)
rel = lambda u: 'src/machdep/sparc/%s.c' % u
part = lambda nn, b: 'scratch/p1040/iter/%s/parts/%s' % (vid(nn), b + '.body')
cand = lambda nn, u: 'scratch/p1040/iter/%s/%s.c' % (vid(nn), u)
out = lambda nn, u: 'P1040%s__%s__%s.o' % (vid(nn), UNITS[u][0], u)
collect_path = lambda nn: 'scratch/p1040/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p1040/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p1040/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_fpar.py) ----
def own_text(text):
    """the whole text of a unit (plan 1029.4): LF only."""
    assert '\r' not in text and text.startswith('/*') and text.endswith('\n')
    return text


def commands_from(g1x_text, nn):
    """[dep, compile] per unit, [EXPECT] per unit: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 980 loop)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    R, E = [], []
    for u in UNITS:
        xl = MDC.sparc_x_line(m[0], out(nn, u))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + rel(u)
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + rel(u)]
        R += [dep, comp]
        E.append('EXPECT ' + out(nn, u))
    return R, E


def jt_check(ob, unit):
    """plan 1011.2: at each jump-table word of the unit exactly one __text relocation, a 4-byte non-pcrel VANILLA, local to __TEXT,__text
    (symbolnum = the __text section index, not extern) or scattered with its value inside __text; returns (ok, problems, other text
    VANILLA addresses)."""
    s = spec(unit)
    tx = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')]
    if len(tx) != 1:
        return False, ['no single __text'], []
    tx = tx[0]
    van = [r for i, r, pair in R.entries(tx.get('relocs', [])) if R.type_name(r) == 'VANILLA']
    by = collections.defaultdict(list)
    for r in van:
        by[r['address']].append(r)
    prob = []
    words = {a + j: a for a in s['jt'] for j in range(4)}                  # plan 1022.4 6c: no relocation of any other kind on a table word
    prob += [(words[r['address']], 'other kind') for i, r, pair in R.entries(tx.get('relocs', []))
             if r['address'] in words and (R.type_name(r) != 'VANILLA' or r['address'] != words[r['address']])]
    for a in s['jt']:
        rs = by.get(a, [])
        if len(rs) != 1:
            prob.append((a, 'count %d' % len(rs)))
            continue
        r = rs[0]
        if r['length'] != 2 or r['pcrel']:
            prob.append((a, 'shape'))
        elif r.get('scattered'):
            if not (tx['addr'] <= r['value'] < tx['addr'] + tx['size']):
                prob.append((a, 'scattered target'))
        elif r.get('extern') or r.get('symbolnum') != tx['index']:
            prob.append((a, 'target'))
    other = sorted(a for a in by if a not in s['jt'])
    return not prob, prob[:40], other[:40]


def text_refs_check(ob, unit, orig_text):
    """plan 1025.4: (ok, problems): every sethi of the original whose value lies in the kernel image has exactly a HI22 relocation at its
    word; every original call that leaves the unit has a WDISP30 relocation; no VANILLA but on the jump-table words (plan 1027.4 4a); no two
    entries on one word."""
    tx = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')]
    if len(tx) != 1:
        return False, ['no single __text']
    by = collections.defaultdict(list)
    for i, q, pair in R.entries(tx[0].get('relocs', [])):
        by[q['address']].append(R.type_name(q))
    a0, jt = spec(unit)['funcs'][0][1], set(spec(unit)['jt'])
    prob = [(a, t) for a, t in sorted(by.items()) if len(t) != 1 or (t[0] == 'VANILLA') != (a in jt) or a % 4]
    for o in range(0, len(orig_text), 4):
        if o in jt:                                                     # a table word is no instruction (jt_check has its relocation)
            continue
        x = int.from_bytes(orig_text[o:o + 4], 'big')
        if a0 + o in CONST_SETHI:                                       # plan 1031.5: this word must have no relocation
            if by.get(o) or x >> 30 or x >> 22 & 7 != 4 or (x << 10) & 0xffffffff != CONST_SETHI[a0 + o]:
                prob.append((o, 'constant', by.get(o)))
            continue
        if x >> 30 == 0 and x >> 22 & 7 == 4 and IMAGE_LO <= (x << 10) & 0xffffffff < IMAGE_HI and by.get(o) != ['HI22']:
            prob.append((o, 'sethi', by.get(o)))
        if x >> 30 == 1:
            t = (a0 + o + (x << 2)) & 0xffffffff
            if not a0 <= t < a0 + len(orig_text) and by.get(o) != ['WDISP30']:
                prob.append((o, 'call', by.get(o)))
    return not prob, prob[:40]


def lo_check(ob, unit):
    """plan 1039.4: the LO10 relocations of the text exactly at the original instructions with the low part of an address."""
    tx = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')]
    return len(tx) == 1 and sorted(q['address'] for i, q, pair in R.entries(tx[0].get('relocs', [])) if R.type_name(q) == 'LO10') == LO_SITES[unit]


def own_commons(unit):
    return {n: z for b in UNITS[unit][1] for n, z in OWN_COMMONS[b].items()}


def gates(ob, syms, unit, original_names, image_names, targets, orig_text):
    s = spec(unit)
    funcs, a0, sd, sb = s['funcs'], s['funcs'][0][1], s['data'], s['bss']
    secs = [(x['segname'], x['sectname']) for x in ob['sections']]
    size = {(x['segname'], x['sectname']): x['size'] for x in ob['sections']}
    stype = {(x['segname'], x['sectname']): x.get('flags', 0) & 0xff for x in ob['sections']}
    if sd is None:                                                      # plan 1011.2: a unit without data
        want = [('__TEXT', '__text')]
        sec_ok = (secs == want and size[('__TEXT', '__text')] == MDC.size_of(funcs) and stype[('__TEXT', '__text')] == 0)
    else:
        want = [('__TEXT', '__text'), ('__DATA', '__data')] + ([('__DATA', '__bss')] if sb else [])
        sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
                  and stype[('__TEXT', '__text')] == 0 and stype[('__DATA', '__data')] == 0
                  and sd['size'][0] <= size[('__DATA', '__data')] <= sd['size'][1]
                  and (not sb or (size[('__DATA', '__bss')] == sb['size'] and stype[('__DATA', '__bss')] == 1)))
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    dext = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and x[3])
    dloc = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and not x[3])
    bdefs = sorted((x[4], x[0]) for x in syms if x[1] == 'SECT' and x[2] == '__bss')
    bss_ok = (not sb and not bdefs) or (sb and [o for o, n in bdefs] == sb['locals']
                                        and all(not x[3] for x in syms if x[1] == 'SECT' and x[2] == '__bss'))
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(x['sectname'], r['address']) for x in ob['sections'] for r in x.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    pins = {('__TEXT', '__text'): a0}
    if sd is not None:
        pins[('__DATA', '__data')] = sd['addr']
    if sb:
        pins[('__DATA', '__bss')] = sb['addr']
    align_ok = all(k in pins and pins[k] % (1 << x['align']) == 0
                   for x in ob['sections'] for k in [(x['segname'], x['sectname'])]) if all('align' in x for x in ob['sections']) else False
    dsize = size.get(('__DATA', '__data'))
    if sd is None:
        defs_ok = (tdefs == sorted((n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in funcs)
                   and not dext and not dloc and not ds and not other_sect and bool(bss_ok))
        relocs_ok = not ds
    else:
        defs_ok = (tdefs == sorted((n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in funcs)
                   and dext == sorted((n, 'SECT', '__data', True, o) for n, e, o in sd['defs'])
                   and dsize is not None and len({x[4] for x in dloc}) == len(dloc) and {x[4] for x in dloc} == set(sd['locals']) and not other_sect and bool(bss_ok))
        relocs_ok = (len(ds) == 1 and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == sd['relocs']
                     and ds[0].get('nreloc', 0) == len(sd['relocs']))
    jok, jprob, jother = jt_check(ob, unit)
    tok, tprob = text_refs_check(ob, unit, orig_text)
    com = {x[0]: x[4] for x in rest if x[1] == 'COMMON'}
    own = own_commons(unit)
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=dsize,
        definitions_ok=defs_ok,
        local_data=sorted((x[4], x[0]) for x in dloc),
        bss_local_order=bdefs,
        data_reloc_addrs=relocs_ok,
        jump_tables_ok=jok,
        jump_table_problems=jprob,
        text_vanilla_other=jother,
        text_refs_ok=tok,
        text_ref_problems=tprob,
        lo_sites_ok=lo_check(ob, unit),
        undefined_ok=sorted(x[0] for x in rest) == UNDEFINED[unit] and all(x[1] == 'UNDF' for x in rest),
        own_commons_ok=all(com.get(n) == z for n, z in own.items()),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all(e and n in original_names and ((k == 'UNDF' and v == 0) or (k == 'COMMON' and (HEADER_COMMONS.get(n) == v or n in own))) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted((x[0], x[4]) for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS and k != 'jump_table_problems')


def reloc_mask(n, relocs):
    """byte mask of the __data relocation fields: every entry must be a non-pcrel 4-byte VANILLA (pointer word) inside the section."""
    m = bytearray(n)
    for r in relocs:
        a = r['address']
        assert r['type'] == 0 and r['length'] == 2 and not r['pcrel'] and 0 <= a and a + 4 <= n, r
        for j in range(4):
            m[a + j] = 1
    return m


def data_check(unit, db, relocs, orig, l1_data):
    """bytes outside the relocation fields = the original prefix; the unit's strings start at their offsets, not in a relocation field,
    after a NUL, right after a table (plan 1029.4) or right after a relocation field (plan 1004.4: a string may follow a pointer word) or at the start of a body's data
    (plan 1027.5); relocation addresses exactly the
    unit's; the relocation fields by L1 (no byte difference, no reference that differs or is unverified, one L1 reference per relocation);
    the uncovered tail of the original interval zero; the length in the unit's range; the original interval length."""
    s = spec(unit)['data']
    if s is None:                                                        # plan 1011.2: a unit without data must have no __data
        return dict(ok=db is None and not relocs, length=None if db is None else len(db), absent=True)
    if db is None:
        return dict(ok=False, length=None)
    try:
        m = reloc_mask(len(db), relocs)
    except AssertionError:
        return dict(ok=False, length=len(db), relocs=len(relocs), reloc_shape=False)
    ds = [BODY[b]['data'] for b in UNITS[unit][1] if BODY[b]['data'] is not None]
    starts = {d['addr'] - ds[0]['addr'] for d in ds}                     # plan 1027.5: a body's first string may follow a named datum
    fits = len(db) <= len(orig)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(len(db)))
    content = fits and all(k < len(db) and not m[k] and orig[k] != 0 and (k in starts or orig[k - 1] == 0 or m[k - 1] or k in s['ends']) for k in s['strings'])
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    tail = orig[len(db):] if fits else None
    ra = sorted(x['address'] for x in relocs)
    r = dict(length=len(db), relocs=len(relocs), reloc_shape=True, masked_prefix=masked, content=content, l1_data=l1,
             uncovered=len(tail) if fits else None, uncovered_zero=fits and tail == b'\0' * len(tail),
             reloc_addrs_ok=ra == s['relocs'], size_ok=s['size'][0] <= len(db) <= s['size'][1], orig_len_ok=len(orig) == s['orig'])
    r['ok'] = bool(masked and content and l1 and r['uncovered_zero'] and r['reloc_addrs_ok'] and r['size_ok'] and r['orig_len_ok'])
    return r


def want_places(unit):
    s = spec(unit)
    if s['data'] is None:
        return {'__TEXT,__text': hex(s['funcs'][0][1])}
    w = {'__TEXT,__text': hex(s['funcs'][0][1]), '__DATA,__data': hex(s['data']['addr'])}
    if s['bss']:
        w['__DATA,__bss'] = hex(s['bss']['addr'])
    return w


def judge(unit, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty, bss_relocs):
    """the plan 999 judge: 'supported' on OBJECT_MATCH with clean entries, the data check and empty stderr; with a __bss the bss-only rule."""
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    if not gate_ok(g):
        return dict(status='gate', **none)
    s = spec(unit)
    a0 = s['funcs'][0][1]
    want = [(n, [a - a0, a - a0 + z], [a, a + z]) for n, a, z in s['funcs']]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements == want_places(unit) and len(tf) == len(s['funcs'])
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = (shape and clean and data_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH'
           and l1['reasons'] == [] and stderr_empty is True)
    bss = False
    if not sup and s['bss']:
        def unv_ok(f):
            ds = f['data_sections']
            if f['verdict'] == 'MATCH':
                return all(v == 'ok' for v in ds.values()) and '__DATA,__bss' not in ds
            return (f['verdict'] == 'MATCH_UNVERIFIED' and ds.get('__DATA,__bss') == 'unverified'
                    and all(v == 'ok' for k, v in ds.items() if k != '__DATA,__bss'))
        users = sorted(f['names'][0] for f in tf if '__DATA,__bss' in f['data_sections'])
        bss = (shape and clean and data_ok and all(unv_ok(f) for f in functions) and users == s['bss']['users']
               and bss_relocs >= len(s['bss']['users']) and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY and stderr_empty is True)
    return dict(status='supported' if sup else BSS_STATUS if bss else 'not supported',
                text_data_supported=sup or bss, bss_only_unverified=bss, supported=sup)


def forms_of(statuses):
    return collections.OrderedDict((f, all(statuses.get(u) in OK_STATUS[u] for u in us)) for f, us in FORMS.items())


def string_starts(d, ptr, ends=()):
    """plan 1004.4: maximal printable runs (32..126, 9, 10) of one or more characters (plan 1034.4) ended by NUL, not overlapping a pointer word,
    starting at 0, after a NUL, right after a pointer word or at a table end (offsets into d; ptr = pointer-word offsets, ends = table ends)."""
    pm = bytearray(len(d))
    for o in ptr:
        for j in range(4):
            pm[o + j] = 1
    pr = lambda c: 32 <= c < 127 or c in (9, 10)
    st, i = [], 0
    while i < len(d):
        if pm[i] or not pr(d[i]):
            i += 1
            continue
        ok_start = i == 0 or d[i - 1] == 0 or pm[i - 1] or i in ends
        j = i
        while j < len(d) and not pm[j] and pr(d[j]):
            j += 1
        if ok_start and j < len(d) and d[j] == 0 and not pm[j]:
            st.append(i)
        i = j
    return st


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC1037[0]))
    assert sha(REC1037[0]).startswith(REC1037[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 1037
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(rel(u) not in w for u in UNITS)
    return w


def unit_text(nn, u):
    T = [open(part(nn, b), encoding='latin1', newline='').read() for b in ['H'] + UNITS[u][1]]
    assert all(t.endswith('}\n') for t in T[1:])
    return own_text(''.join(T))


def b2_ok(nn):
    """plan 1040.2: the functions of F2 are those of plan 1039 p02, byte for byte."""
    t = open(PINNED_B2[0], encoding='latin1', newline='').read()
    return t.count(PINNED_B2[1]) == 1 and open(part(nn, 'B2'), encoding='latin1', newline='').read() == '\n' + t[t.index(PINNED_B2[1]):]


def cand_texts_ok(nn):
    return b2_ok(nn) and all(open(cand(nn, u), encoding='latin1', newline='').read() == unit_text(nn, u) for u in UNITS)


def manifest_of(nn):
    return dict(plan=1040, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added={rel(u): sha(cand(nn, u)) for u in UNITS},
                sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in PARTS})


def stage_check(nn):
    bw = base_check()
    assert cand_texts_ok(nn)
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {rel(u): sha(cand(nn, u)) for u in UNITS}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + len(UNITS) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == h for k, h in added.items())
    assert m == manifest_of(nn)
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st      # plan 1004.4 claim 19
    for u in UNITS:                                                    # the units, composed (plan 1034.2)
        c = cand(nn, u)
        assert not os.path.exists(c), c
        with open(c, 'w', encoding='latin1', newline='') as f:
            f.write(unit_text(nn, u))
    assert cand_texts_ok(nn)
    shutil.copytree(BASE, st, symlinks=False)
    for u in UNITS:
        d = os.path.join(st, rel(u))
        assert not os.path.exists(d)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(manifest_of(nn), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(UNITS))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1040 (%s): the two byte-probe units compiled for SPARC '
                '(the x86 G1X machdep.c line, sources moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def outputs_map(exps):
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, outputs_map(exps))
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, r_)) == h and os.path.getsize(os.path.join(rdir, r_)) == int(sz)
                                 for h, sz, r_ in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid(nn) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, r_ = l.split(' ')
                assert r_ not in man
                man[r_] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed,
                                                                                                   outputs_map(exps))
    return rdir, pub, base, status, chk, failed


def original_ok(O):
    """the original (plans 1038, 1040.1): the two ranges lie side by side, their functions contiguous, exactly their names, no symbol at the
    thirteen unnamed entries, a save instruction at the end (the next function); over the unique addresses: the calls of the unnamed functions, one entry each, and
    no other entry with a call but the functions; the words that point into the ranges are exactly the 119 table words, each the pinned target of its
    value; no unimp word; the one constant; for each unit: the calls and the data references out of it are exactly UNDEFINED, the low parts of
    addresses exactly LO_SITES; the SCCS text with its fill, no symbol in it, the next datum after it; the image bounds."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    val = lambda a: int.from_bytes(O.img.read(a, 4), 'big')
    secs = O.img.o['sections']
    sec = lambda v: [s_['sectname'] for s_ in secs if s_['addr'] <= v < s_['addr'] + s_['size']]
    allf = [f for b in BODY.values() for f in b['funcs']]
    loc = list(UNNAMED.values())
    at = {n: a for n, a, z in allf}
    T0, T1 = RANGES['B1'][0], RANGES['B2'][1]
    ok = len(allf) == 41 and len(at) == 41 and [n for b in BODY.values() for n in b['local_text']] == loc and len(loc) == 13
    ok = ok and MDC.contiguous(allf) and allf[0][1] == T0 and allf[-1][1] + allf[-1][2] == T1 and val(T1) & 0xffffe000 == 0x9de3a000
    ok = ok and all(BODY[b]['funcs'][0][1] == r0 and BODY[b]['funcs'][-1][1] + BODY[b]['funcs'][-1][2] == r1 for b, (r0, r1) in RANGES.items())
    ok = ok and all(at[n] == a and not [y for y in syms if y['value'] == a] and O.single(n) is None for a, n in UNNAMED.items())
    ok = ok and all(O.single(n) == a for n, a, z in allf if n not in loc)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n in at if n not in loc)
    tw = {at[n] + o + 4 * k: at[n] + t for n, (o, ts) in TABLES.items() for k, t in enumerate(ts)}
    ok = ok and len(tw) == 119 and all(val(x) == t for x, t in tw.items())
    ok = ok and {x for x in range(T0, T1, 4) if T0 <= val(x) < T1} == set(tw) and not [x for x in range(T0, T1, 4) if val(x) >> 22 == 0]
    call, const, refs = collections.defaultdict(list), {}, []            # refs: (place, target, whether a low part)
    for n, a, z in allf:
        hi = {}                                                          # linear; a register is forgotten when it is written
        for q in range(a, a + z, 4):
            if q in tw:
                continue
            v = val(q)
            rd, rs = v >> 25 & 31, v >> 14 & 31
            if v >> 30 == 1:
                t = (q + (v << 2)) & 0xffffffff
                call[t].append(n)
                refs.append((q, t, False))
            elif v >> 30 == 0 and v >> 22 & 7 == 4:
                h = (v << 10) & 0xffffffff
                hi.pop(rd, None)
                if sec(h) or IMAGE_LO <= h < IMAGE_HI:
                    if q in CONST_SETHI:
                        const[q] = h
                    else:
                        hi[rd] = h
            elif v >> 30 >= 2:
                if v >> 13 & 1 and rs in hi:
                    refs.append((q, hi[rs] + (v & 0x1fff if not v & 0x1000 else (v & 0x1fff) - 0x2000), True))
                if v >> 30 == 2 or not v >> 19 & 4:                      # a store (op3 bit 2) does not write rd
                    hi.pop(rd, None)
    for unit, (key, bodies) in UNITS.items():
        u0, u1 = RANGES[bodies[0]][0], RANGES[bodies[-1]][1]
        mine = [(q, t, lo) for q, t, lo in refs if u0 <= q < u1]
        out_ = {t for q, t, lo in mine if not u0 <= t < u1}
        ok = ok and sorted(q - u0 for q, t, lo in mine if lo) == LO_SITES[unit] and all(sec(t) for t in out_)
        ok = ok and {O.single(n) for n in UNDEFINED[unit]} == out_ and len(out_) == len(UNDEFINED[unit]) and UNDEFINED[unit] == sorted(UNDEFINED[unit])
    ok = ok and {n: sorted(call.get(a, ())) for a, n in UNNAMED.items()} == {n: sorted(c) for n, c in CALLED.items()} and const == CONST_SETHI
    low = {q: (val(q) << 10) & 0xffffffff for q in range(T0, T1, 4) if q not in tw and val(q) >> 30 == 0 and val(q) >> 22 & 7 == 4}
    ok = ok and {q: h for q, h in low.items() if IMAGE_LO <= h < IMAGE_HI and not sec(h)} == CONST_SETHI                # below the first section: a constant
    ok = ok and not {t for t in call if T0 <= t < T1} - set(at.values())
    d0 = SCCS[0]
    ok = ok and O.img.read(d0, 32) == SCCS[1] and O.img.read(d0 - 1, 1) == b'\0' and O.img.read(d0 + 32, 12) == b'device_type\0' and d0 % 8 == 0
    ok = ok and not [y for y in syms if d0 <= y['value'] < d0 + 32] and BODY['B1']['data']['addr'] == d0
    ok = ok and IMAGE_LO <= min(s_['addr'] for s_ in secs) and max(s_['addr'] + s_['size'] for s_ in secs) <= IMAGE_HI
    return bool(ok)


def compare_unit(nn, unit, O, base, status, run_ok, global_ok, original_names, image_names, j):
    import macho_obj
    s = spec(unit)
    u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)))
    p = os.path.join(base, out(nn, unit))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(unit, run_ok, dep_ok, False, None, None, None, None, global_ok, False, u['stderr_empty'], 0))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    tg = FBM.reloc_targets(ob, d)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(ob, syms, unit, original_names, image_names, tg, O.img.read(s['funcs'][0][1], MDC.size_of(s['funcs'])))
    u['gates'] = g
    u['commons_original_section'] = {n: [sx['sectname'] for sx in O.img.o['sections'] if O.single(n) is not None
                                         and sx['addr'] <= O.single(n) < sx['addr'] + sx['size']] for n, z in g['commons']}
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = {k: {a: b for a, b in v.items() if not a.startswith('_')} for k, v in (c.get('sections') or {}).items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16], ref_diff_offsets=f['ref_diff_offsets'][:16],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    orig = O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] is not None else None      # plan 1011.2
    u['data'] = data_check(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                           ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    if len(ds) == 1 and s['data'] is not None:                            # diagnostics: the first differing data offsets (outside relocations)
        db = d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']]
        try:
            m = reloc_mask(len(db), ds[0]['relocs'])
        except AssertionError:
            m = bytearray(len(db))
        u['data_diff_offsets'] = [k for k in range(min(len(db), len(orig))) if not m[k] and db[k] != orig[k]][:32]
        u['data_reloc_extra'] = sorted(set(r_['address'] for r_ in ds[0]['relocs']) - set(s['data']['relocs']))[:32]
        u['data_reloc_missing'] = sorted(set(s['data']['relocs']) - set(r_['address'] for r_ in ds[0]['relocs']))[:32]
    tsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
    bsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    u['bss_relocs'] = sum(1 for i, q, pair in R.entries(tsec['relocs']) for b in bsec
                          if (not q.get('scattered') and not q.get('extern') and q.get('symbolnum') == b['index'])
                          or (q.get('scattered') and q.get('value') is not None and b['addr'] <= q['value'] < b['addr'] + b['size']))
    u.update(judge(unit, run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty'],
                   u['bss_relocs']))
    return u


def cmd_compare(nn, outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check(nn)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    S['previous_ok'] = sha(REC1037[0]).startswith(REC1037[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((u, compare_unit(nn, u, O, base, status, run_ok, S['global_ok'], original_names, image_names, j))
                                         for j, u in enumerate(UNITS))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['forms'] = forms_of(S['status'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC1037[0], W.G1X_CMD] + [part(nn, b) for b in PARTS] + \
        [cand(nn, u) for u in UNITS] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=1040, decision=['D378'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_fpar.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the two units are two forms of the same text, not a proof of the original files, and other cuts are not tested; the owner of the SCCS text is an inference; '
                          'the file, structure, field, macro, static and variable names are '
                          'provisional; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, forms=S['forms'],
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), stderr_empty=v['stderr_empty'],
                                         gates={a: b for a, b in (v.get('gates') or {}).items()}, targets_outside=v.get('targets_outside'),
                                         data_diff_offsets=v.get('data_diff_offsets'), data_reloc_extra=v.get('data_reloc_extra'),
                                         data_reloc_missing=v.get('data_reloc_missing'),
                                         functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                                     f['ref_diff_offsets']) for f in v.get('functions', [])],
                                         stderr=v['stderr'][:1500]) for k, v in S['units'].items()}), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1], a[2])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
