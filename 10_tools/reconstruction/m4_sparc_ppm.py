#!/usr/bin/env python3
"""m4_sparc_ppm.py -- plan 999 (M4-SPARC-69, D337): byte probe of the sparc-356 fragment (plan 997.5): text [0xf00b25d0, 0xf00b374c)
4,476 B, 24 entries, in four bodies: P peekpoke (_peek ... _pokec, 736 B, __bss [0xf013178c, +12) two local statics), M memlist
(_getmemlist, _searchpromtree, 908 B, __data [0xf011dd20, +128) two local words and five strings, __bss [0xf0131798, +4) one local),
D1 devpath (_path_getdecodefunc ... five unnamed statics, 2,276 B, __data [0xf011dda0, +536) one local word and 20 strings) and D2 obio
(_obio_encode_reg, _obio_match, 556 B, __data [0xf011dfb8, +480): a local word, _dev_path_opstab with 18 pointer words (six to its own name
strings, twelve to the two functions), _hex_unit_devices, 17 strings).  The candidate is one shared head and four bodies
(scratch/p999/iter/pNN/parts/); seven units are composed from them (compose: head + bodies, byte for byte) -- the four bodies alone (form
F4) and three joined pairs P+M, M+D1, D1+D2 (forms PM, MD1, D12) -- added at src/bsd/dev/sparc/ to a copy of m3p996-stage and compiled with
the plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile per unit), one run m4p999-sparc-pNN.
Each unit is judged with the plan 980 checks generalised to its body specification, plus the plan 984.4 targets_inside gate (plan 999.2,
999.4): sections exactly the unit's; text definitions = the unit's functions at their relative places (the unnamed ones local); __data
definitions exactly the unit's (place, name, external) and __bss locals exactly the unit's names (their order is recorded, not judged);
__data relocations exactly at the unit's pointer words; other symbols only external undefined (value 0) or COMMON with an original defined
name; local names not image names; no external relocation designating a local; every local relocation target inside its section;
alignment of the pinned places; the __data length inside the unit's range with the bytes outside the relocation fields equal to the
original and the uncovered rest zero, the relocation fields by L1; empty -M and compile stderr; l1_sparc with the text, data and bss pinned:
'supported' on OBJECT_MATCH, 'text and data supported, bss unverified' when only the zero-fill __bss is unverified and exactly the unit's
bss users are MATCH_UNVERIFIED.  A form is supported when each of its units is one of the two.  07 unchanged; SPARC only; nothing is
accepted here; file, structure, field, static and variable names are provisional and the original file division is not decided here.
  python3 10_tools/reconstruction/m4_sparc_ppm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p996-stage'
BASE_SHA = '66d52a8747c85c81bd0f4563a13e169f615b70c346f2ba87a0686f26591a5caf'   # = the plan 996 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p996/tools-post.txt'
REC996 = ('09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json', '4d632301')
MAX_ITER = 12                                       # plan 999.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
T0, T1 = 0xf00b25d0, 0xf00b374c
LEFT = ('_mmrw', 0xf00b23c8, 520)
RIGHT = '_esp_identify'
DATA_ALL = (0xf011dd20, 0xf011e198)
BSS_ALL = (0xf013178c, 0xf013179c)
HEAD = 'head.c'
MARK = '/* end of the shared head */\n'


def _seq(a0, pairs):
    out, a = [], a0
    for n, s in pairs:
        out.append((n, a, s))
        a += s
    return out


def _opstab_relocs():
    """(offset in the D2 data, 'data' | 'text') of the 18 pointer words of _dev_path_opstab (+4): name +0, encode +8, match +12."""
    r = []
    for i in range(6):
        b = 4 + 16 * i
        r += [(b, 'data'), (b + 8, 'text'), (b + 12, 'text')]
    return r


BODY = collections.OrderedDict([
    ('peekpoke', dict(funcs=_seq(0xf00b25d0, [('_peek', 112), ('_peekc', 104), ('_peekl', 112), ('_pokel', 136), ('_poke', 136), ('_pokec', 136)]),
                      local_text=[], data=None,
                      bss=dict(addr=0xf013178c, size=12, locals=['_jb', '_saved_jb'],
                               users=['_peek', '_peekc', '_peekl', '_pokel', '_poke', '_pokec']))),
    ('memlist', dict(funcs=_seq(0xf00b28b0, [('_getmemlist', 764), ('_searchpromtree', 144)]), local_text=[],
                     data=dict(addr=0xf011dd20, orig=128, size=(125, 128), defs=[('_memlist_debug', False, 0), ('_memlistbuf', False, 4)],
                               relocs=[], strings=[0xf011dd28, 0xf011dd40, 0xf011dd58, 0xf011dd70, 0xf011dd98]),
                     bss=dict(addr=0xf0131798, size=4, locals=['_memlistsize'], users=['_getmemlist']))),
    ('devpath', dict(funcs=_seq(0xf00b2c3c, [('_path_getdecodefunc', 84), ('_path_getencodefunc', 116), ('_path_getmatchfunc', 84),
                                             ('_path_getname', 96), ('_path_matchnode', 220), ('_path_walk_layer', 92), ('_path_to_devi', 316),
                                             ('_path_to_nodeid', 36), ('_path_to_subdev', 60), ('_get_part_from_path', 152),
                                             ('_path_matchdevi', 140), ('_path_findnodebyname', 92), ('_devi_to_path', 636), ('_hex_unit', 152)]),
                     local_text=['_path_getname', '_path_matchnode', '_path_walk_layer', '_path_matchdevi', '_hex_unit'],
                     data=dict(addr=0xf011dda0, orig=536, size=(530, 536), defs=[('_path_debug', False, 0)], relocs=[],
                               strings=[0xf011dda8, 0xf011ddd0, 0xf011dde0, 0xf011dde8, 0xf011ddf0, 0xf011de20, 0xf011de30, 0xf011de50,
                                        0xf011de70, 0xf011dea0, 0xf011ded0, 0xf011df08, 0xf011df38, 0xf011df40, 0xf011df50, 0xf011df58,
                                        0xf011df68, 0xf011df70, 0xf011df80, 0xf011df98]),
                     bss=None)),
    ('obio', dict(funcs=_seq(0xf00b3520, [('_obio_encode_reg', 304), ('_obio_match', 252)]), local_text=[],
                  data=dict(addr=0xf011dfb8, orig=480, size=(480, 480),
                            defs=[('_obio_debug', False, 0), ('_dev_path_opstab', True, 4), ('_hex_unit_devices', True, 0xb0)],
                            relocs=_opstab_relocs(),
                            strings=[0xf011e030, 0xf011e038, 0xf011e040, 0xf011e048, 0xf011e058, 0xf011e060, 0xf011e070, 0xf011e098,
                                     0xf011e0c8, 0xf011e0d0, 0xf011e0d8, 0xf011e108, 0xf011e110, 0xf011e138, 0xf011e140, 0xf011e148,
                                     0xf011e178]),
                  bss=None)),
])
UNITS = collections.OrderedDict([                   # name: (key, bodies, __data length range of the unit or None)
    ('peekpoke', ('P', ['peekpoke'], None)),
    ('memlist', ('M', ['memlist'], (125, 128))),
    ('devpath', ('D', ['devpath'], (530, 536))),
    ('obio', ('O', ['obio'], (480, 480))),
    ('peekmem', ('PM', ['peekpoke', 'memlist'], (125, 128))),
    ('memdev', ('MD', ['memlist', 'devpath'], (658, 664))),
    ('devobio', ('DO', ['devpath', 'obio'], (1012, 1016))),
])
FORMS = collections.OrderedDict([('F4', ['peekpoke', 'memlist', 'devpath', 'obio']), ('PM', ['peekmem', 'devpath', 'obio']),
                                 ('MD1', ['peekpoke', 'memdev', 'obio']), ('D12', ['peekpoke', 'memlist', 'devobio'])])
OK_STATUS = ('supported', 'text and data supported, bss unverified')
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size', 'bss_local_order')    # diagnostics, not gates
BSS_ONLY = ['__DATA,__bss: unverified']


def spec(unit):
    """the unit's specification from its bodies: funcs, local_text, data (addr, orig, size range, defs, relocs, strings; offsets from the
    unit's data start), bss (addr, size, locals, users)."""
    key, bodies, dsize = UNITS[unit]
    B = [BODY[b] for b in bodies]
    funcs = [f for b in B for f in b['funcs']]
    assert MDC.contiguous(funcs)
    ds = [b['data'] for b in B if b['data']]
    data = None
    if ds:
        a0 = ds[0]['addr']
        assert all(ds[k]['addr'] + ds[k]['orig'] == ds[k + 1]['addr'] for k in range(len(ds) - 1))
        data = dict(addr=a0, orig=sum(d['orig'] for d in ds), size=dsize,
                    defs=sorted((n, e, d['addr'] - a0 + o) for d in ds for n, e, o in d['defs']),
                    relocs=sorted((d['addr'] - a0 + o, k) for d in ds for o, k in d['relocs']),
                    strings=sorted(s - a0 for d in ds for s in d['strings']))
    bs = [b['bss'] for b in B if b['bss']]
    bss = None
    if bs:
        assert all(bs[k]['addr'] + bs[k]['size'] == bs[k + 1]['addr'] for k in range(len(bs) - 1))
        bss = dict(addr=bs[0]['addr'], size=sum(b['size'] for b in bs), locals=sorted(n for b in bs for n in b['locals']),
                   users=sorted(n for b in bs for n in b['users']))
    return dict(key=key, bodies=bodies, funcs=funcs, local_text=[n for b in B for n in b['local_text']], data=data, bss=bss)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p999-%s-stage' % vid(nn)
rid = lambda nn: 'm4p999-sparc-%s' % vid(nn)
rel = lambda u: 'src/bsd/dev/sparc/%s.c' % u
part = lambda nn, b: 'scratch/p999/iter/%s/parts/%s' % (vid(nn), HEAD if b == HEAD else b + '.body')
cand = lambda nn, u: 'scratch/p999/iter/%s/%s.c' % (vid(nn), u)
out = lambda nn, u: 'P999%s__%s__%s.o' % (vid(nn), UNITS[u][0], u)
collect_path = lambda nn: 'scratch/p999/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p999/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p999/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_ppm.py) ----
def compose(head, bodies):
    """head + bodies, byte for byte; the head ends with MARK and occurs once."""
    assert head.endswith(MARK) and head.count(MARK) == 1 and not any(MARK in b for b in bodies)
    return head + ''.join(bodies)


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


def gates(ob, syms, unit, original_names, image_names, targets):
    s = spec(unit)
    funcs, a0 = s['funcs'], s['funcs'][0][1]
    secs = [(x['segname'], x['sectname']) for x in ob['sections']]
    size = {(x['segname'], x['sectname']): x['size'] for x in ob['sections']}
    stype = {(x['segname'], x['sectname']): x.get('flags', 0) & 0xff for x in ob['sections']}
    want = [('__TEXT', '__text')] + ([('__DATA', '__data')] if s['data'] else []) + ([('__DATA', '__bss')] if s['bss'] else [])
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and (not s['data'] or (s['data']['size'][0] <= size[('__DATA', '__data')] <= s['data']['size'][1]
                                     and stype[('__DATA', '__data')] == 0))
              and (not s['bss'] or (size[('__DATA', '__bss')] == s['bss']['size'] and stype[('__DATA', '__bss')] == 1)))
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted((x[0], x[3], x[4]) for x in syms if x[1] == 'SECT' and x[2] == '__data')
    bdefs = [x for x in syms if x[1] == 'SECT' and x[2] == '__bss']
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(x['sectname'], r['address']) for x in ob['sections'] for r in x.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    wrel = [o for o, k in s['data']['relocs']] if s['data'] else []
    pins = {('__TEXT', '__text'): a0}
    if s['data']:
        pins[('__DATA', '__data')] = s['data']['addr']
    if s['bss']:
        pins[('__DATA', '__bss')] = s['bss']['addr']
    align_ok = all(k in pins and pins[k] % (1 << x['align']) == 0
                   for x in ob['sections'] for k in [(x['segname'], x['sectname'])]) if all('align' in x for x in ob['sections']) else False
    bss_ok = (not s['bss'] and not bdefs) or (s['bss'] and sorted(x[0] for x in bdefs) == s['bss']['locals']
                                              and all(not x[3] and 0 <= x[4] < s['bss']['size'] for x in bdefs))
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in funcs)
                        and ddefs == (s['data']['defs'] if s['data'] else []) and bss_ok and not other_sect),
        bss_local_order=sorted((x[4], x[0]) for x in bdefs),
        data_reloc_addrs=(len(ds) == 0 and not wrel) or (len(ds) == 1 and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == wrel
                                                       and ds[0].get('nreloc', 0) == len(wrel)),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS)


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
    """bytes outside the relocation fields = the original prefix, the unit's strings start at their offsets in the object (no relocation
    inside them), relocation addresses exactly the unit's, the relocation fields by L1 (no byte difference, no reference that differs or is
    unverified, one L1 reference per relocation), the uncovered tail of the original interval zero, the length in the unit's range."""
    s = spec(unit)['data']
    if s is None:
        return dict(ok=db is None and not relocs, none=True)
    if db is None:
        return dict(ok=False, length=None)
    try:
        m = reloc_mask(len(db), relocs)
    except AssertionError:
        return dict(ok=False, length=len(db), relocs=len(relocs), reloc_shape=False)
    fits = len(db) <= len(orig)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(len(db)))
    content = all(k < len(db) and not m[k] and orig[k] != 0 and (k == 0 or orig[k - 1] == 0) for k in s['strings'])
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    tail = orig[len(db):] if fits else None
    ra = sorted(x['address'] for x in relocs)
    r = dict(length=len(db), relocs=len(relocs), reloc_shape=True, masked_prefix=masked, content=content, l1_data=l1,
             uncovered=len(tail) if fits else None, uncovered_zero=fits and tail == b'\0' * len(tail),
             reloc_addrs_ok=ra == [o for o, k in s['relocs']], size_ok=s['size'][0] <= len(db) <= s['size'][1], orig_len_ok=len(orig) == s['orig'])
    r['ok'] = bool(masked and content and l1 and r['uncovered_zero'] and r['reloc_addrs_ok'] and r['size_ok'] and r['orig_len_ok'])
    return r


def want_places(unit):
    s = spec(unit)
    w = {'__TEXT,__text': hex(s['funcs'][0][1])}
    if s['data']:
        w['__DATA,__data'] = hex(s['data']['addr'])
    if s['bss']:
        w['__DATA,__bss'] = hex(s['bss']['addr'])
    return w


def judge(unit, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty, bss_relocs):
    """the plan 980 judge with the unit's bss users ('text and data supported, bss unverified' only for a unit with a __bss)."""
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
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported',
                text_data_supported=sup or bss, bss_only_unverified=bss, supported=sup)


def forms_of(statuses):
    return collections.OrderedDict((f, all(statuses.get(u) in OK_STATUS for u in us)) for f, us in FORMS.items())


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC996[0]))
    assert sha(REC996[0]).startswith(REC996[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 996
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(rel(u) not in w for u in UNITS)
    return w


def unit_text(nn, u):
    return compose(open(part(nn, HEAD), encoding='latin1').read(), [open(part(nn, b), encoding='latin1').read() for b in UNITS[u][1]])


def cand_texts_ok(nn):
    return all(open(cand(nn, u), encoding='latin1').read() == unit_text(nn, u) for u in UNITS)


def stage_check(nn):
    bw = base_check()
    assert cand_texts_ok(nn)
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {rel(u): sha(cand(nn, u)) for u in UNITS}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + len(UNITS) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == h for k, h in added.items())
    assert m == dict(plan=999, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in [HEAD] + list(BODY)})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st), st
    for u in UNITS:                                                    # the seven units, composed (plan 999.2)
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
    json.dump(dict(plan=999, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={rel(u): sha(cand(nn, u)) for u in UNITS},
                   sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in [HEAD] + list(BODY)}),
              open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(UNITS))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 999 (%s): the sparc-356 byte-probe units (peekpoke, memlist, devpath, obio and the joined pairs) compiled for SPARC '
                '(the x86 G1X machdep.c line, source moved), from %s\n' % (vid(nn), stage(nn)))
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
    """the original (plan 999.1): the 24 functions at their addresses, contiguous, the unnamed ones with no section symbol at their address,
    exactly the 19 external names as section symbols inside [T0, T1); _mmrw ends at T0, _esp_identify at T1; inside the data
    [0xf011dd20, 0xf011e198) exactly _dev_path_opstab and _hex_unit_devices at their places, the 42 strings at their places (printable,
    NUL-terminated, preceded by a NUL), exactly 18 aligned words pointing into an image section (the opstab words: names to the six name
    strings, encode/match to the two D2 functions), every other byte zero; "mmrw" right before, _esp_step567 right after; no section symbol
    inside the bss [0xf013178c, 0xf013179c)."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    ok = True
    allf = [f for b in BODY.values() for f in b['funcs']]
    loc = [n for b in BODY.values() for n in b['local_text']]
    ok = ok and MDC.contiguous(allf) and allf[0][1] == T0 and allf[-1][1] + allf[-1][2] == T1 and len(allf) == 24
    for n, a, z in allf:
        ok = ok and ((not any(y['value'] == a for y in syms)) if n in loc else O.single(n) == a)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, z in allf if n not in loc) and len(loc) == 5
    ok = ok and O.single(LEFT[0]) == LEFT[1] and LEFT[1] + LEFT[2] == T0 and O.single(RIGHT) == T1
    ok = ok and not any(LEFT[1] < y['value'] < T0 for y in syms)
    d0, d1 = DATA_ALL
    d = O.img.read(d0, d1 - d0)
    ok = ok and sorted((y['name'], y['value']) for y in syms if d0 <= y['value'] < d1) == [('_dev_path_opstab', 0xf011dfbc), ('_hex_unit_devices', 0xf011e068)]
    ok = ok and O.img.read(0xf011dd18, 8) == b'mmrw\0\0\0\0' and O.single('_esp_step567') == d1
    strs = [a for b in BODY.values() if b['data'] for a in b['data']['strings']]
    cov = bytearray(d1 - d0)
    for a in strs:
        k = a - d0
        e = d.index(b'\0', k)
        ok = ok and e > k and d[k - 1] == 0 and all(32 <= c < 127 or c in (9, 10) for c in d[k:e])
        for j in range(k, e + 1):
            cov[j] = 1
    ob = BODY['obio']['data']
    secs = O.img.o['sections']
    ptr = [k for k in range(0, d1 - d0, 4) if any(s_['addr'] <= int.from_bytes(d[k:k + 4], 'big') < s_['addr'] + s_['size'] for s_ in secs)]
    want = sorted(ob['addr'] - d0 + o for o, kind in ob['relocs'])
    ok = ok and ptr == want and len(strs) == 42
    names = sorted(ob['strings'][:6])
    for o, kind in ob['relocs']:
        v = int.from_bytes(d[ob['addr'] - d0 + o:ob['addr'] - d0 + o + 4], 'big')
        ok = ok and (v in names if kind == 'data' else v in (0xf00b3520, 0xf00b3650))
        for j in range(ob['addr'] - d0 + o, ob['addr'] - d0 + o + 4):
            cov[j] = 1
    ok = ok and all(cov[j] or d[j] == 0 for j in range(d1 - d0))
    ok = ok and not any(BSS_ALL[0] <= y['value'] < BSS_ALL[1] for y in syms)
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
    g = gates(ob, syms, unit, original_names, image_names, tg)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16], ref_diff_offsets=f['ref_diff_offsets'][:16],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    orig = O.img.read(s['data']['addr'], s['data']['orig']) if s['data'] else None
    u['data'] = data_check(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                           ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    tsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
    bidx = [x['index'] for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    u['bss_relocs'] = 0
    if bidx:                                                              # plan 963 form
        import sparc_reloc as R
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(x['index'] == bidx[0] and x['addr'] <= r['value'] < x['addr'] + x['size'] for x in ob['sections']):
                u['bss_relocs'] += 1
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
    S['previous_ok'] = sha(REC996[0]).startswith(REC996[1])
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
    S['supported_F4'] = S['forms']['F4']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC996[0], W.G1X_CMD] + [part(nn, b) for b in [HEAD] + list(BODY)] + \
        [cand(nn, u) for u in UNITS] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=999, decision=['D337'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_ppm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the four bodies are clues from the data, bss and alignment layout, not a proof of the original files; the joined forms test '
                          'whether the bytes can decide the division; a zero-fill __bss cannot be compared by content and the order of its locals is '
                          'not judged; the file, structure, field, static and variable names are provisional; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, forms=S['forms'],
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), stderr_empty=v['stderr_empty'],
                                         bss_relocs=v.get('bss_relocs'), gates={a: b for a, b in (v.get('gates') or {}).items()},
                                         targets_outside=v.get('targets_outside'),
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
