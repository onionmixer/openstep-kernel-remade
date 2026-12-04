#!/usr/bin/env python3
"""m4_sparc_zcm.py -- plan 969 (D285, D287): byte probe of the unit ZC (the zs common part) between _zsa_process (0xf00ba918, 828 B, not
accepted) and _zsintr_hi (0xf00bb4d0, plan 961 zsasm.s): text [0xf00bac54, 0xf00bb4d0) 2172 B (nine external functions); __data 0xf011fb10,
304 B (D287 partition P4: G11 offsets [328, 632)) with four external definitions, one unnamed zero word at 0 (a local static), ten pointer
words and eight strings (the two-character "zs" at 56 is checked apart from the scanner).
Iteration pNN: the candidate scratch/p969/iter/pNN/zs_common.c added at src/bsd/dev/sparc/ to a copy of m3p968-stage, compiled with the plan 947
SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p969-sparc-pNN.  Judged as plan 967 (gates,
l1_sparc with the sections pinned, relocation-aware data check, empty stderr) with the __data relocation addresses exactly RELOC_ADDRS, the
__data exactly 304 B and the "zs" string in place (plan 969.4).  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_zcm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p968-stage'
BASE_SHA = 'a86ec0ab5ebc3cd7e46f80eda4fd50641de74bdd186fcb391ce7833d6d3b05fd'   # = the plan 968 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p968/tools-post.txt'
REC968 = ('09_validation/reconstruction/m4-sparc-ed-adopt-20261204.json', '807c43b2')
MAX_ITER = 8                                        # plan 969.3
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
NEIGHBOURS = (('_zsa_process', 0xf00ba918, 828), ('_zsintr_hi', 0xf00bb4d0, None))   # plan 969.3
REL = 'src/bsd/dev/sparc/zs_common.c'
KEY = 'Z1'
UNIT = 'zs_common'
FUNCS = [('_zsidentify', 0xf00bac54, 60), ('_zsattach', 0xf00bac90, 984), ('_zslevel6intr', 0xf00bb068, 288), ('_zsopinit', 0xf00bb188, 52),
         ('_zsintr', 0xf00bb1bc, 144), ('_zsnull_attach', 0xf00bb24c, 464), ('_zsnull_intr', 0xf00bb41c, 72), ('_zsnull_softint', 0xf00bb464, 28),
         ('_zsstealkey', 0xf00bb480, 80)]
LOCAL_TEXT = []
DATA = 0xf011fb10
DATA_LEN = (304, 304)                               # exactly (plan 969.4): the end is the next interval's sccsid
DATA_SYMS = 4
DATA_DEFS = [('_debug_flag', 'SECT', '__data', True, 60), ('_zs_ops', 'SECT', '__data', True, 4), ('_zs_proto', 'SECT', '__data', True, 292),
             ('_zsops_null', 'SECT', '__data', True, 188)]
N_STRINGS = 7                                       # found by strings_from (four characters or more)
STRING_OFFSETS = [64, 96, 144, 168, 216, 240, 264]
ZS_STRING = (56, b'zs\0')                           # the two-character string (zsidentify), checked apart from the scanner
LOCAL_DATA = 0                                      # plan 969.1: one non-external __data definition allowed here (a zero word, no symbol in the
                                                    # original, read and incremented by _zsattach only); its name is provisional
LOCAL_SIZE = 4
RELOC_ADDRS = [8, 12, 188, 192, 196, 200, 204, 208, 292, 296]   # plan 969.3: _zs_ops 2, _zsops_null 6, _zs_proto 2
RELOC_TARGETS = ['_zsidentify', '_zsattach', '_zsnull_attach', '_zsnull_intr', '_zsnull_intr', '_zsnull_intr', '_zsnull_intr',
                 '_zsnull_softint', '_zsops_null', '_zsops_async']
BEFORE = bytes.fromhex('0000000100000000')          # G11 offsets 320-328 (ZA's first-open flag and the 8-byte alignment gap)
AFTER = b'@(#)fbutil.c '
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p969-%s-stage' % vid(nn)
rid = lambda nn: 'm4p969-sparc-%s' % vid(nn)
cand = lambda nn: 'scratch/p969/iter/%s/zs_common.c' % vid(nn)
out = lambda nn: 'P969%s__%s__%s.o' % (vid(nn), KEY, UNIT)
collect_path = lambda nn: 'scratch/p969/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p969/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p969/%s-tools-post.txt' % vid(nn))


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
    """C strings (printable run >= 4 then NUL) in b, scanned as plan 965/967 facts: [(offset, bytes incl. NUL)]."""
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
    """MH_OBJECT, SPARC big-endian; sections exactly __text (2172) and one ordinary __data of a size in DATA_LEN (inclusive), no __bss; text
    definitions = the 9 original names at their relative places (external); external data definitions = data_defs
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


def data_check_z(db, relocs, orig, strings, l1_data):
    """data_check plus (plan 969.4): the __data relocation addresses are exactly RELOC_ADDRS, the section is exactly as long as the original
    interval (304), and its last word (_zs_proto's terminating null) is zero.  strings includes the two-character "zs"."""
    r = data_check(db, relocs, orig, strings, l1_data)
    r['reloc_addrs'] = sorted(x['address'] for x in relocs)
    r['reloc_addrs_ok'] = r['reloc_addrs'] == RELOC_ADDRS
    r['exact_size_ok'] = db is not None and len(db) == len(orig) == DATA_LEN[1]
    r['terminator_ok'] = db is not None and len(db) >= 4 and db[-4:] == bytes(4)
    r['zs_string_ok'] = ZS_STRING in strings
    r['ok'] = bool(r['ok'] and r['reloc_addrs_ok'] and r['exact_size_ok'] and r['terminator_ok'] and r['zs_string_ok'])
    return r


def want_places():
    return {'__TEXT,__text': hex(FUNCS[0][1]), '__DATA,__data': hex(DATA)}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified}]; stderr_empty: the -M and the compile
    stderr are both empty (plan 967.3; a supported probe needs it)."""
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
           and l1['reasons'] == [] and stderr_empty is True)
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC968[0]))
    assert sha(REC968[0]).startswith(REC968[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 968
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and REL not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {REL: sha(cand(nn))}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 1 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=969, iteration=vid(nn), base=BASE, base_manifest_sha256=base_sha(), stage=stage(nn), added=added, sources={REL: cand(nn)})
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
    json.dump(dict(plan=969, iteration=vid(nn), base=BASE, base_manifest_sha256=base_sha(), stage=st, added={REL: sha(cand(nn))},
                   sources={REL: cand(nn)}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 969 (%s): the zs common byte-probe candidate (Z1 zs_common) compiled for SPARC (the x86 G1X machdep.c line, '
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
    """the unit in the original (plan 969.3/969.4): the nine functions at their addresses, contiguous, between the two neighbours; the data
    interval: BEFORE right before it and AFTER right after its 304 bytes, the four external data definitions, the seven scanned strings at
    STRING_OFFSETS and "zs" at 56, the ten pointer words = RELOC_TARGETS, the word at LOCAL_DATA zero with no symbol, the last word zero.
    Returns (ok, data_defs, strings incl. "zs", original data bytes)."""
    syms = O.img.o['symbols']
    (n0, a0, s0), (n1, a1, s1) = NEIGHBOURS
    ok = O.single(n0) == a0 and a0 + s0 == FUNCS[0][1] and O.single(n1) == a1 and FUNCS[-1][1] + FUNCS[-1][2] == a1 and MDC.contiguous(FUNCS)
    for n, a, s in FUNCS:
        ok = ok and O.single(n) == a
    d1 = DATA + DATA_LEN[1]
    orig = O.img.read(DATA, DATA_LEN[1])
    ok = ok and O.img.read(DATA - len(BEFORE), len(BEFORE)) == BEFORE and O.img.read(d1, len(AFTER)) == AFTER and orig[-4:] == bytes(4)
    dd = data_defs_from(syms, DATA, d1)
    ok = ok and dd == sorted(DATA_DEFS)
    st = strings_from(orig)
    ok = ok and len(st) == N_STRINGS and [k for k, s in st] == STRING_OFFSETS
    ok = ok and orig[ZS_STRING[0]:ZS_STRING[0] + len(ZS_STRING[1])] == ZS_STRING[1]
    ok = ok and [orig[a:a + 4] for a in RELOC_ADDRS] == [O.single(n).to_bytes(4, 'big') for n in RELOC_TARGETS]
    ok = ok and orig[LOCAL_DATA:LOCAL_DATA + LOCAL_SIZE] == b'\0' * LOCAL_SIZE
    ok = ok and not any(DATA + LOCAL_DATA <= y['value'] < DATA + LOCAL_DATA + LOCAL_SIZE for y in syms if not y['stab'] and y['kind'] == 'SECT')
    return ok, dd, sorted(st + [ZS_STRING]), orig


def compare_unit(nn, O, base, status, run_ok, global_ok, orig_names, data_defs, strings, orig_data, image_names=None):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn), source_sha256=sha(cand(nn)))
    p = os.path.join(base, out(nn))
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    u['dep_stderr'] = open(os.path.join(base, '_log', '00.err'), 'rb').read().decode('latin1')[:3000]
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')[:6000]
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, global_ok, False, None))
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
    u['data'] = data_check_z(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [], orig_data,
                           strings, l1d)
    u['stderr_empty'] = (open(os.path.join(base, '_log', '00.err'), 'rb').read() == b'' and open(os.path.join(base, '_log', '01.err'), 'rb').read() == b'')
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty']))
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
    S['previous_ok'] = sha(REC968[0]).startswith(REC968[1])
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
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC968[0], W.G1X_CMD, cand(nn)] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=969, decision=['D285', 'D287'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_zcm.py', 'm4_sparc_edm.py', 'm4_sparc_icm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the unit ZC (zs common text and its data from G11 offset 328, D287 partition P4) is a hypothesis from the text references, '
                          'the string alignment observed in reconstructed objects and the names, not a proof of the original file; P2 is not excluded '
                          'by the bytes; the word at __data 0 comes from a provisional local static of the candidate; the file name is provisional; '
                          'a supported probe is not an acceptance',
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
