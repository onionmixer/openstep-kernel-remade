#!/usr/bin/env python3
"""m4_sparc_fbm.py -- plan 986 (M4-SPARC-56, D321): byte probe of the fb fragment (plan 985.5): the 8 external functions _fbopen ..
_s24_attach, text [0xf00bb570, 0xf00bb6fc) 396 B, and their __data [0xf011fc40, 0xf011fd68) (the fbutil.c sccsid string, the ops tables
_cg14_ops, _sx_ops, _s24_ops, the int _ns24, eight strings, six pointer words into the fragment's text; zeros after 0xf011fd5c).  Two source
forms are compiled in one run (plan 986.2 as amended in 986.4): F1 one file fball.c (all 8 functions) and F4 four files fbutil.c, cg14.c,
sx.c, s24.c; each is added at src/bsd/dev/sparc/ to a copy of m3p981-stage and compiled with the plan 947 SPARC line of the x86 G1X
machdep.c line with the source moved there (-M and compile per unit), one run m4p986-sparc-pNN.  Judged per unit (the plan 984 checks
without the prefix): sections exactly __text and an ordinary __data; the text definitions are all the unit's functions at their relative
places, all external; the external data symbols at their original offsets; local data symbols recorded, none with an image name; the __data
relocations exactly the original pointer words (all VANILLA, none cut); external undefined symbols only with names defined in the original
image, COMMON only with original names; no external relocation designating a local; every local or scattered relocation target inside its
object section; alignment of the pinned places; the __data length inside the unit's allowed range with the original's rest zero and the
bytes outside the relocation fields equal to the original; L1 (__TEXT,__text and __DATA,__data at the unit's original places) OBJECT_MATCH
with every function MATCH; the -M and compile stderr empty (recorded separately as 'stderr').  Form F1 is supported when its unit is,
form F4 when all four are.  07 unchanged; SPARC only; nothing is accepted here.  The file, structure, field and variable names are
provisional; the original file division and the owners of the commons are not decided by this probe.
  python3 10_tools/reconstruction/m4_sparc_fbm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import sparc_reloc as R
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p981-stage'
BASE_SHA = 'db0a5174681ea29fd8c6d9528d387b94552bcd42e44a14e4567de34773759a77'   # = the plan 981 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p981/tools-post.txt'
REC981 = ('09_validation/reconstruction/m4-sparc-rs-adopt-20261205.json', '85cfb324')
MAX_ITER = 12                                       # plan 986.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
F_FB = [('_fbopen', 0xf00bb570, 40), ('_fbgetpage', 0xf00bb598, 40)]
F_CG = [('_cg14_identify', 0xf00bb5c0, 100), ('_cg14_attach', 0xf00bb624, 20)]
F_SX = [('_sx_identify', 0xf00bb638, 68), ('_sx_attach', 0xf00bb67c, 20)]
F_S24 = [('_s24_identify', 0xf00bb690, 80), ('_s24_attach', 0xf00bb6e0, 28)]
FUNCS = F_FB + F_CG + F_SX + F_S24
T0, T1 = 0xf00bb570, 0xf00bb6fc
D0, D1 = 0xf011fc40, 0xf011fd68                     # the fragment's data interval (plan 986.1); content ends at 0xf011fd5c
LEFT = ('_zszwrite', 0xf00bb564)
RIGHT = '_kmopen'
DATA_SYMS = [('_cg14_ops', 0xf011fc60), ('_sx_ops', 0xf011fcc8), ('_ns24', 0xf011fd10), ('_s24_ops', 0xf011fd14)]
STRINGS = [(0xf011fc40, b'@(#)fbutil.c 1.1 88/09/20 SMI\0'), (0xf011fc98, b'SUNW,cgfourteen\0'), (0xf011fca8, b'cgfourteen\0'),
           (0xf011fcb8, b'%s identified.\n\0'), (0xf011fd00, b'SUNW,sx\0'), (0xf011fd08, b'sx\0'), (0xf011fd48, b'SUNW,tcx\0'),
           (0xf011fd58, b'tcx\0')]
TEXT_PTRS = {0xf011fc64: '_cg14_identify', 0xf011fc68: '_cg14_attach', 0xf011fccc: '_sx_identify', 0xf011fcd0: '_sx_attach',
             0xf011fd18: '_s24_identify', 0xf011fd1c: '_s24_attach'}
ZEROS = [(0xf011fc3c, 0xf011fc40), (0xf011fc5e, 0xf011fc60), (0xf011fd5c, 0xf011fd68)]


def _unit(key, rel, funcs, data, dmin, dmax, defs):
    """defs: [(name, image address)] of the external data symbols inside [data, data + dmax)."""
    return dict(key=key, rel=rel, funcs=funcs, data=data, dmin=dmin, dmax=dmax,
                data_defs=[(n, 'SECT', '__data', True, a - data) for n, a in defs],
                ptrs=sorted(a - data for a in TEXT_PTRS if data <= a < data + dmax),
                ptr_text={a - data: n for a, n in TEXT_PTRS.items() if data <= a < data + dmax})


U = collections.OrderedDict([
    ('fball', _unit('A', 'src/bsd/dev/sparc/fball.c', FUNCS, 0xf011fc40, 284, 296, DATA_SYMS)),
    ('fbutil', _unit('U', 'src/bsd/dev/sparc/fbutil.c', F_FB, 0xf011fc40, 30, 32, [])),
    ('cg14', _unit('C', 'src/bsd/dev/sparc/cg14.c', F_CG, 0xf011fc60, 104, 104, DATA_SYMS[:1])),
    ('sx', _unit('X', 'src/bsd/dev/sparc/sx.c', F_SX, 0xf011fcc8, 67, 72, DATA_SYMS[1:2])),
    ('s24', _unit('S', 'src/bsd/dev/sparc/s24.c', F_S24, 0xf011fd10, 76, 88, DATA_SYMS[2:])),
])
FORMS = collections.OrderedDict([('F1', ['fball']), ('F4', ['fbutil', 'cg14', 'sx', 's24'])])
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size', 'local_data')   # diagnostics, not gates


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p986-%s-stage' % vid(nn)
rid = lambda nn: 'm4p986-sparc-%s' % vid(nn)
cand = lambda nn, u: 'scratch/p986/iter/%s/%s' % (vid(nn), os.path.basename(U[u]['rel']))
out = lambda nn, u: 'P986%s__%s__%s.o' % (vid(nn), U[u]['key'], u)
collect_path = lambda nn: 'scratch/p986/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p986/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p986/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_fbm.py) ----
def commands_from(g1x_text, nn):
    """[dep u, compile u for each unit], [EXPECT u]: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 978 loop)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    runs, exps = [], []
    for u in U:
        xl = MDC.sparc_x_line(m[0], out(nn, u))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + U[u]['rel']
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + U[u]['rel']]
        runs += [dep, comp]
        exps.append('EXPECT ' + out(nn, u))
    return runs, exps


def outputs_map(exps):
    """{compile command index: EXPECT name} = {2j + 1: unit j} (plan 986.4 claim 7b)."""
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


def size_of(u):
    return sum(s for n, a, s in U[u]['funcs'])


def want_ptrs(u, n):
    """the unit's original pointer-word offsets wholly inside a __data of n bytes, and whether n cuts one."""
    p = U[u]['ptrs']
    return [x for x in p if x + 4 <= n], any(x < n < x + 4 for x in p)


def concat_f1(texts, head):
    """F1 = the shared head once + the bodies of the four F4 files in text order (plan 986.4 claim 6); texts: {unit: F4 file text}; every
    F4 file must start with exactly the head, and the bodies keep their initialized definitions in place."""
    parts = []
    for u in FORMS['F4']:
        t = texts[u]
        assert t.startswith(head), u
        parts.append(t[len(head):])
    return head + ''.join(parts)


def reloc_targets(ob, raw):
    """[(section key, address, type, target section key, target object address, inside)] for every local or scattered relocation of the
    object (plan 984.4 claim 13: L1's local path does not check that the target lies inside its section)."""
    res = []
    byidx = {s['index']: s for s in ob['sections']}

    def sect_at(v):
        for s in ob['sections']:
            if s['addr'] <= v < s['addr'] + s['size']:
                return s
        return None
    for s in ob['sections']:
        for i, r, pair in R.entries(s.get('relocs', [])):
            t = R.type_name(r)
            if t == 'PAIR' or (not r.get('scattered') and r.get('extern')):
                continue
            w = 1 << r['length']
            a = r['address']
            F = int.from_bytes(raw[s['offset'] + a:s['offset'] + a + w], 'big')
            if t in ('HI22', 'LO10'):
                v = R.split_value(t, F, pair)
            elif t in ('WDISP22', 'WDISP30'):
                v = (s['addr'] + a + R.disp_of(t, F)) & 0xffffffff
            else:
                v = F
            if r.get('scattered'):
                T = sect_at(r['value'])
            else:
                T = byidx.get(r['symbolnum'])
            inside = T is not None and T['addr'] <= v < T['addr'] + T['size']
            res.append(('%s,%s' % (s['segname'], s['sectname']), a, t, None if T is None else '%s,%s' % (T['segname'], T['sectname']),
                        v, inside))
    return res


def gates(ob, syms, u, defined_names, image_names, targets):
    """MH_OBJECT, SPARC big-endian; sections exactly __text and one ordinary __data; the text definitions = all the unit's functions at their
    relative places, all external, the __text size = their sum; the external __data definitions = the unit's data_defs exactly; local __data
    definitions recorded, none with an image name; no other section definition; the __data relocations exactly at the unit's pointer words
    inside the __data length (none cut); others only external undefined (value 0) or external COMMON, both with a name defined in the
    original image; no external relocation designates a local; every local/scattered relocation target inside its section; the pinned
    places are multiples of the section alignments; no duplicate names."""
    unit = U[u]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')]
    tdefs = sorted(((x[4], x) for x in syms if x[1] == 'SECT' and x[2] == '__text'))
    a0 = unit['funcs'][0][1]
    defs_text = [x for o, x in tdefs] == [(n, 'SECT', '__text', True, a - a0) for n, a, s in unit['funcs']]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == size_of(u)
              and stype[('__DATA', '__data')] == 0)
    dext = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and x[3])
    dloc = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and not x[3])
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    n = size.get(('__DATA', '__data'))
    wp, cut = want_ptrs(u, n) if n is not None else ([], True)
    pins = {('__TEXT', '__text'): a0, ('__DATA', '__data'): unit['data']}
    align_ok = all(k_ in pins and pins[k_] % (1 << s['align']) == 0
                   for s in ob['sections'] for k_ in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=n,
        definitions_ok=bool(defs_text) and dext == sorted(unit['data_defs']) and not other_sect,
        local_data=[(x[0], x[4]) for x in dloc],
        data_reloc_addrs=len(ds) == 1 and not cut and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == wp
                         and ds[0].get('nreloc', 0) == len(wp),
        local_names_ok=not any(x in image_names for x in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all(e and ((kd == 'UNDF' and v == 0) or kd == 'COMMON') and nm in defined_names for nm, kd, ss, e, v in rest),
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


def data_check(u, db, relocs, orig, l1_data):
    """plan 986.2: the object __data (L bytes) against the original D_u[0, L): dmin <= L <= dmax, no pointer word cut by L; the relocations
    exactly the unit's pointer words inside L, each a VANILLA word; the bytes outside the relocation fields equal to the original; the
    original's rest D_u[L, dmax) zero; L1's __DATA,__data clean with one reference per relocation."""
    unit = U[u]
    if db is None:
        return dict(ok=False, length=None)
    n = len(db)
    try:
        m = reloc_mask(n, relocs)
    except AssertionError:
        return dict(ok=False, length=n, relocs=len(relocs), reloc_shape=False)
    wp, cut = want_ptrs(u, n)
    fits = unit['dmin'] <= n <= unit['dmax'] and n <= len(orig)
    addrs = sorted(r['address'] for r in relocs)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(n))
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    tail_zero = fits and orig[n:] == b'\0' * (len(orig) - n)
    orig_len_ok = len(orig) == unit['dmax']
    ok = bool(fits and not cut and addrs == wp and masked and l1 and tail_zero and orig_len_ok)
    return dict(ok=ok, length=n, relocs=len(relocs), reloc_shape=True, fits=fits, cut=cut, reloc_addrs_ok=addrs == wp,
                masked_prefix=masked, l1_data=l1, uncovered=len(orig) - n if fits else None, uncovered_zero=tail_zero, orig_len_ok=orig_len_ok)


def want_places(u):
    return {'__TEXT,__text': hex(U[u]['funcs'][0][1]), '__DATA,__data': hex(U[u]['data'])}


def judge(u, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified, data_sections}].  'supported' with
    everything clean and L1 OBJECT_MATCH; 'stderr' when only the stderr is not empty; otherwise 'not supported' with the MATCH count."""
    none = dict(supported=False, matched=None)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    matched = sum(1 for f in tf if f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'])
    if not gate_ok(g):
        return dict(status='gate', supported=False, matched=matched)
    fs = U[u]['funcs']
    a0 = fs[0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in fs]
    shape = (placements == want_places(u) and len(tf) == len(fs) and len(functions) == len(fs)
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified']
                and all(v == 'ok' for v in f['data_sections'].values()) for f in functions)
    good = shape and clean and data_ok and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == []
    if good and stderr_empty is True:
        st = 'supported'
    elif good:
        st = 'stderr'
    else:
        st = 'not supported'
    return dict(status=st, supported=st == 'supported', matched=matched)


def forms_of(statuses):
    """{form: supported} from {unit: status}: F1 when fball is supported, F4 when all four are."""
    return collections.OrderedDict((f, all(statuses.get(u) == 'supported' for u in us)) for f, us in FORMS.items())


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC981[0]))
    assert sha(REC981[0]).startswith(REC981[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 981
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and not any(U[u]['rel'] in w for u in U)
    return w


def added_of(nn):
    return {U[u]['rel']: sha(cand(nn, u)) for u in U}


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = added_of(nn)
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + len(U) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == v for k, v in added.items())
    assert m == dict(plan=986, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[u]['rel']: cand(nn, u) for u in U})
    return w


def cand_texts_ok(nn):
    """F1 = concat_f1 of the four F4 files with the head of fbutil.c up to the marker line (plan 986.4 claim 6)."""
    t = {u: open(cand(nn, u)).read() for u in U}
    mk = '/* end of the shared head */\n'
    assert all(t[u].count(mk) == 1 for u in FORMS['F4']) and t['fball'].count(mk) == 1
    head = t['fbutil'][:t['fbutil'].index(mk) + len(mk)]
    return t['fball'] == concat_f1({u: t[u] for u in FORMS['F4']}, head)


def cmd_stage(nn):
    base_check()
    assert cand_texts_ok(nn)
    st = stage(nn)
    assert not os.path.exists(st) and all(os.path.isfile(cand(nn, u)) for u in U), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in U:
        d = os.path.join(st, U[u]['rel'])
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=986, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added=added_of(nn),
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(U))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 986 (%s): the fb byte-probe candidates (F1 fball, F4 fbutil cg14 sx s24) compiled for SPARC '
                '(the x86 G1X machdep.c line, source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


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
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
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
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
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
    """the original (plan 986.1): the 8 functions at their addresses, contiguous, exactly their external names as section symbols inside
    [T0, T1), _zszwrite starting at LEFT and nothing between it and T0 but itself, _kmopen at T1; the data interval: exactly DATA_SYMS as
    the image definitions inside [D0, D1) (external), the eight strings at their places, exactly the six aligned words TEXT_PTRS pointing into
    an image section and each at its function, the ZEROS intervals zero."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    f = FUNCS
    ok = MDC.contiguous(f) and f[0][1] == T0 and f[-1][1] + f[-1][2] == T1 and len(f) == 8
    ok = ok and all(O.single(n) == a for n, a, s in f)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, s in f)
    ok = ok and all(y['ext'] for y in syms if T0 <= y['value'] < T1)
    ok = ok and O.single(LEFT[0]) == LEFT[1] and not any(LEFT[1] < y['value'] < T0 for y in syms) and O.single(RIGHT) == T1
    dd = sorted((y['name'], y['value'], bool(y['ext'])) for y in syms if D0 <= y['value'] < D1)
    ok = ok and dd == sorted((n, a, True) for n, a in DATA_SYMS)
    ok = ok and all(O.img.read(a, len(s)) == s for a, s in STRINGS)
    secs = O.img.o['sections']
    d = O.img.read(D0, D1 - D0)
    word = lambda k: int.from_bytes(d[k:k + 4], 'big')
    ptr = {D0 + k: word(k) for k in range(0, D1 - D0, 4) if any(s['addr'] <= word(k) < s['addr'] + s['size'] for s in secs)}
    ok = ok and sorted(ptr) == sorted(TEXT_PTRS) and all(O.single(TEXT_PTRS[a]) == v for a, v in ptr.items())
    ok = ok and all(O.img.read(a, b - a) == b'\0' * (b - a) for a, b in ZEROS)
    return bool(ok)


def compare_unit(nn, u, j, O, base, status, run_ok, global_ok, defined_names, image_names):
    import macho_obj
    unit = U[u]
    s = collections.OrderedDict(source=cand(nn, u), source_sha256=sha(cand(nn, u)))
    p = os.path.join(base, out(nn, u))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    s['dep_stderr'] = de.decode('latin1')[:3000]
    s['stderr'] = ce.decode('latin1')[:6000]
    s['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        s.update(judge(u, run_ok, dep_ok, False, None, None, None, None, global_ok, False, s['stderr_empty']))
        return s
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    s['object'] = [p, sha(p)]
    s['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    s['symbols'] = sorted(syms)
    tg = reloc_targets(ob, d)
    s['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(ob, syms, u, defined_names, image_names, tg)
    s['gates'] = g
    places = {k: int(v, 16) for k, v in want_places(u).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    s['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    s['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    s['sections_l1'] = c.get('sections')
    s['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           unverified_why=f['refs_unverified'][:8], diff_offsets=f['diff_offsets'][:24], ref_diff_offsets=f['ref_diff_offsets'][:24],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    s['data'] = data_check(u, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                           O.img.read(unit['data'], unit['dmax']), l1d)
    s.update(judge(u, run_ok, dep_ok, True, g, s['l1'], s['placements'], s['functions'], global_ok, s['data']['ok'], s['stderr_empty']))
    return s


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
    S['cand_texts_ok'] = cand_texts_ok(nn)
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    S['previous_ok'] = sha(REC981[0]).startswith(REC981[1])
    gk = ('image_sha_ok', 'stage_ok', 'cand_texts_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')
    S['global_ok'] = all(S[k] for k in gk)
    defined_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] in ('SECT', 'ABS')}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((u, compare_unit(nn, u, j, O, base, status, run_ok, S['global_ok'], defined_names, image_names))
                                         for j, u in enumerate(U))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['forms'] = forms_of(S['status'])
    S['supported'] = any(S['forms'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC981[0], W.G1X_CMD] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=986, decision=['D321'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are written from the original bytes; '
                          'the fragment (plan 985.5) is a ledger clue, not a proof of the original files; F1 and F4 are two hypotheses of the file '
                          'division and the commons order is only a clue; the file, structure, field and variable names are provisional; the owners '
                          'of the commons are not decided; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in gk], run_ok=run_ok, failed=failed, status=S['status'], forms=S['forms']), indent=1))
    for u, v in S['units'].items():
        print(json.dumps(dict(unit=u, status=v['status'], matched=v.get('matched'), sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'),
                              stderr_empty=v['stderr_empty'], targets_outside=v.get('targets_outside'),
                              gates={a: b for a, b in (v.get('gates') or {}).items()},
                              functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                          f['ref_diff_offsets'], f['unverified_why']) for f in v.get('functions', []) if f['verdict'] != 'MATCH'],
                              stderr=v['stderr'][:1500])))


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
