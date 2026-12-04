#!/usr/bin/env python3
"""m4_sparc_icm.py -- plan 965 (D280): byte probe of the in_cksum SCCS interval as one unit, the M2 row sparc-283 between the accepted in_cksum
(ends 0xf0099020) and kern_machdep (_check_cpu_subtype 0xf0099a24): I1 intr_iom (_not_serviced .. _map_addr_to_map with the static helper at
0xf009921c; __data [0xf0113538, 0xf011704a) with 61 pointer words, so the object __data has relocations).
Iteration pNN: the candidate scratch/p965/iter/pNN/intr_iom.c added at src/machdep/sparc/ to a copy of m3p964-stage, compiled with the plan 947
SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p965-sparc-pNN.  Judged by gates (sections,
sizes, definitions incl. the local helper and the 65 external data symbols), l1_sparc with the sections pinned (text and data incl. their
relocation fields), and a relocation-aware data check (bytes outside the __data relocation fields = the original prefix).  07 unchanged;
SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_icm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p964-stage'
BASE_SHA = '36381fed11117d16369620646df3f7ed73db3d78051843aa6c88013381a50410'   # = the plan 964 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p964/tools-post.txt'
REC964 = ('09_validation/reconstruction/m4-sparc-ks-adopt-20261204.json', '455a47aa')
MAX_ITER = 9                                        # plan 965.8 (D283): p09 = p08 with two warning causes fixed
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
NEIGHBOURS = (('_in_cksum', 0xf0098e88, 408), ('_check_cpu_subtype', 0xf0099a24, None))   # in_cksum (plan 953), kern_machdep (plan 950)
REL = 'src/machdep/sparc/intr_iom.c'
KEY = 'I1'
UNIT = 'intr_iom'
FUNCS = [('_not_serviced', 0xf0099020, 60), ('_addintr', 0xf009905c, 216), ('_remintr', 0xf0099134, 232), ('_addioname', 0xf009921c, 96),
         ('_buscheck', 0xf009927c, 280), ('_bp_alloc', 0xf0099394, 304), ('_bp_iom_map', 0xf00994c4, 304), ('_iom_init', 0xf00995f4, 404),
         ('_iom_dvma_pteload', 0xf0099788, 116), ('_iom_pteload', 0xf00997fc, 124), ('_iom_dvma_unload', 0xf0099878, 48),
         ('_iom_pteunload', 0xf00998a8, 48), ('_iom_ptefind', 0xf00998d8, 36), ('_map_addr_to_dvma_pfn', 0xf00998fc, 144),
         ('_map_addr_to_map', 0xf009998c, 152)]
LOCAL_TEXT = ['_addioname']                         # no symbol in the original; provisional name
DATA = 0xf0113538
DATA_LEN = (15122, 15128)                           # inclusive range: last string end .. the next object's __data
DATA_SYMS = 65
N_STRINGS = 21                                      # 18 unnamed + busname_ovec, _svec, _vvec
LOCAL_DATA = 14908                                  # plan 965.5 (D281): one non-external __data definition allowed here (4 zero bytes, no symbol
                                                    # in the original); its name is provisional and not checked, but must not be an image name
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p965-%s-stage' % vid(nn)
rid = lambda nn: 'm4p965-sparc-%s' % vid(nn)
cand = lambda nn: 'scratch/p965/iter/%s/intr_iom.c' % vid(nn)
out = lambda nn: 'P965%s__%s__%s.o' % (vid(nn), KEY, UNIT)
collect_path = lambda nn: 'scratch/p965/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p965/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p965/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_icm.py) ----
def commands_from(g1x_text, nn):
    """[dep, compile], [EXPECT]: the SPARC line of the x86 G1X machdep.c line, source moved."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    xl = MDC.sparc_x_line(m[0], out(nn))
    b = xl.split()
    assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
    w = list(b)
    w[w.index('-c') + 1] = 'src/' + REL
    comp = ' '.join(w)
    assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
    dep = W.dep_line(comp)
    assert dep.split()[-2:] == ['-M', 'src/' + REL]
    return [dep, comp], ['EXPECT ' + out(nn)]


def data_defs_from(symbols, d0, d1):
    """the original's data definitions inside [d0, d1) as gate entries (name, 'SECT', '__data', external, offset)."""
    return sorted((y['name'], 'SECT', '__data', bool(y['ext']), y['value'] - d0) for y in symbols
                  if not y['stab'] and y['kind'] == 'SECT' and d0 <= y['value'] < d1)


def strings_from(b):
    """C strings (printable run >= 4 then NUL) in b, scanned as plan 965 facts: [(offset, bytes incl. NUL)]."""
    res, k = [], 0
    while k < len(b):
        j = k
        while j < len(b) and (32 <= b[j] < 127 or b[j] in (9, 10)):
            j += 1
        if j - k >= 4 and j < len(b) and b[j] == 0:
            res.append((k, bytes(b[k:j + 1])))
            k = j + 1
        else:
            k += 1
    return res


def gates(ob, syms, original_names, data_defs, image_names=None):
    """MH_OBJECT, SPARC big-endian; sections exactly __text (2564) and one ordinary __data of a size in DATA_LEN (inclusive), no __bss; text
    definitions = the 14 original names at their relative places (external) and the local helper; external data definitions = data_defs
    exactly and exactly one non-external __data definition at LOCAL_DATA (plan 965.5, D281); others only external undefined (value 0) or
    external COMMON whose name is an original defined symbol; no duplicate names.  Plan 965.6: no local definition carries an image symbol
    name (image_names, default original_names), no external relocation designates a local definition, and the pinned places are multiples
    of the section alignments."""
    a0 = FUNCS[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(FUNCS)
              and DATA_LEN[0] <= size[('__DATA', '__data')] <= DATA_LEN[1] and stype[('__DATA', '__data')] == 0)
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] in ('__data', '__bss'))
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    inames = original_names if image_names is None else image_names
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    pins = {('__TEXT', '__text'): FUNCS[0][1], ('__DATA', '__data'): DATA}
    align_ok = all(k in pins and pins[k] % (1 << s['align']) == 0
                   for s in ob['sections'] for k in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in LOCAL_TEXT, a - a0) for n, a, s in FUNCS)
                        and [x for x in ddefs if x[3]] == sorted(data_defs)
                        and [x[1:] for x in ddefs if not x[3]] == [('SECT', '__data', False, LOCAL_DATA)] and not other_sect),
        local_names_ok=not any(n in inames for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        align_ok=align_ok,
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in ('commons', 'undefined', 'data_size'))


def reloc_mask(n, relocs):
    """byte mask of the __data relocation fields: every entry must be a non-pcrel 4-byte VANILLA (pointer word) inside the section."""
    m = bytearray(n)
    for r in relocs:
        a = r['address']
        assert r['type'] == 0 and r['length'] == 2 and not r['pcrel'] and 0 <= a and a + 4 <= n, r
        for j in range(4):
            m[a + j] = 1
    return m


def data_check(db, relocs, orig, strings, l1_data):
    """the object's __data against the original interval: bytes outside the relocation fields = the original prefix, the strings in place
    (no relocation inside), the relocation fields themselves by L1 (its __DATA,__data section: no byte difference, no reference that differs
    or is unverified, one L1 reference per relocation)."""
    if db is None:
        return dict(ok=False, length=None)
    try:
        m = reloc_mask(len(db), relocs)
    except AssertionError:
        return dict(ok=False, length=len(db), relocs=len(relocs), reloc_shape=False)
    fits = len(db) <= len(orig)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(len(db)))
    content = all(db[k:k + len(s)] == s and not any(m[k:k + len(s)]) for k, s in strings)
    l1 = (l1_data is not None and l1_data.get('byte_differences') == 0 and l1_data.get('refs_differ') == 0
          and l1_data.get('refs_unverified') == 0 and l1_data.get('references') == len(relocs))
    tail = orig[len(db):] if fits else None
    return dict(ok=bool(masked and content and l1 and tail == b'\0' * len(tail)), length=len(db), relocs=len(relocs), reloc_shape=True,
                masked_prefix=masked, content=content, l1_data=l1, uncovered=len(tail) if fits else None,
                uncovered_zero=fits and tail == b'\0' * len(tail))


def want_places():
    return {'__TEXT,__text': hex(FUNCS[0][1]), '__DATA,__data': hex(DATA)}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified}]."""
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not dep_ok:
        return dict(status='preprocess failed', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not gate_ok(g):
        return dict(status='gate', supported=False)
    a0 = FUNCS[0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in FUNCS]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements == want_places() and len(tf) == len(FUNCS)
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want)))
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = (shape and clean and data_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH'
           and l1['reasons'] == [])
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC964[0]))
    assert sha(REC964[0]).startswith(REC964[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 964
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and REL not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {REL: sha(cand(nn))}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 1 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=965, iteration=vid(nn), base=BASE, base_manifest_sha256=base_sha(), stage=stage(nn), added=added, sources={REL: cand(nn)})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and os.path.isfile(cand(nn)), st
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    assert not os.path.exists(d)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(cand(nn), d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=965, iteration=vid(nn), base=BASE, base_manifest_sha256=base_sha(), stage=st, added={REL: sha(cand(nn))},
                   sources={REL: cand(nn)}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 965 (%s): the in_cksum-interval byte-probe candidate (I1 intr_iom) compiled for SPARC (the x86 G1X machdep.c line, '
                'source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, {1: exps[0].split()[1]})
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
                                                                                                   {1: exps[0].split()[1]})
    return rdir, pub, base, status, chk, failed


def original_facts(O):
    """the unit in the original: the functions at their addresses (the helper without a symbol), contiguous, between the two accepted
    neighbours; the data interval: 4 zero bytes before it (after in_cksum's 76), 6 zero bytes at its end before kern_softint's sccsid, the
    65 data symbols all external, the 21 strings.  Returns (ok, data_defs, strings, original data bytes)."""
    syms = O.img.o['symbols']
    (n0, a0, s0), (n1, a1, s1) = NEIGHBOURS
    ok = O.single(n0) == a0 and a0 + s0 == FUNCS[0][1] and O.single(n1) == a1 and FUNCS[-1][1] + FUNCS[-1][2] == a1 and MDC.contiguous(FUNCS)
    for n, a, s in FUNCS:
        if n in LOCAL_TEXT:
            ok = ok and not any(y['value'] == a for y in syms if not y['stab'] and y['kind'] == 'SECT')
        else:
            ok = ok and O.single(n) == a
    d1 = DATA + DATA_LEN[1]
    orig = O.img.read(DATA, DATA_LEN[1])
    ok = ok and O.img.read(DATA - 4, 4) == b'\0' * 4 and orig[DATA_LEN[0]:] == b'\0' * (DATA_LEN[1] - DATA_LEN[0])
    ok = ok and O.img.read(d1, 19) == b'@(#)kern_softint.c '
    dd = data_defs_from(syms, DATA, d1)
    ok = ok and len(dd) == DATA_SYMS and all(e for n, k, s, e, v in dd)
    st = strings_from(orig)
    ok = ok and len(st) == N_STRINGS and st[-1][0] + len(st[-1][1]) == DATA_LEN[0]
    prev = [k + len(s) for k, s in st if k < LOCAL_DATA]                  # plan 965.5: the gap of the allowed local definition
    ok = ok and orig[LOCAL_DATA:LOCAL_DATA + 4] == b'\0' * 4 and bool(prev) and prev[-1] <= LOCAL_DATA
    ok = ok and not any(DATA + LOCAL_DATA <= y['value'] < DATA + LOCAL_DATA + 4 for y in syms if not y['stab'] and y['kind'] == 'SECT')
    ok = ok and [v for n, k, s, e, v in dd if n == '_dvma_incoherent'] == [LOCAL_DATA + 4]
    return ok, dd, st, orig


def compare_unit(nn, O, base, status, run_ok, global_ok, orig_names, data_defs, strings, orig_data, image_names=None):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn), source_sha256=sha(cand(nn)))
    p = os.path.join(base, out(nn))
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    u['dep_stderr'] = open(os.path.join(base, '_log', '00.err'), 'rb').read().decode('latin1')[:3000]
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')[:6000]
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, global_ok, False))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    g = gates(ob, syms, orig_names, data_defs, image_names)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places().items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16], ref_diff_offsets=f['ref_diff_offsets'][:16],
                           data_sections=sorted(f['data_sections'].items())) for f in c['functions']]
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    u['data'] = data_check(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [], orig_data,
                           strings, l1d)
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok']))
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
    ook, data_defs, strings, orig_data = original_facts(O)
    S['original_ok'] = ook
    S['previous_ok'] = sha(REC964[0]).startswith(REC964[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['unit'] = compare_unit(nn, O, base, status, run_ok, S['global_ok'], orig_names, data_defs, strings, orig_data, image_names)
    S['status'] = S['unit']['status']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC964[0], W.G1X_CMD, cand(nn)] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=965, decision=['D280', 'D281'] + (['D283'] if nn == '09' else []), iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_icm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the one-file unit (row sparc-283 with its data interval) is a hypothesis from the string order and the M2 row, not a proof of the '
                          'original file; _DVMA is an ABS symbol of the original (a link obligation); the 4 zero bytes at __data 14908 come from a provisional '
                          'local static of the candidate (plan 965.5, D281): a local static and an 8-aligned _dvma_incoherent are not told apart by the bytes, '
                          'and "no reference" there is from a heuristic scan only; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    u = S['unit']
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok,
                          failed=failed, status=u['status'], sections=u.get('sections'), l1=u.get('l1'), data=u.get('data'),
                          gates={a: b for a, b in (u.get('gates') or {}).items()},
                          functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'], f['ref_diff_offsets'])
                                     for f in u.get('functions', [])], stderr=u['stderr'][:3000]), indent=1))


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
