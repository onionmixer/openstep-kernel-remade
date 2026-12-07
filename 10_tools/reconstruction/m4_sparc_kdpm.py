#!/usr/bin/env python3
"""m4_sparc_kdpm.py -- plan 993 (M4-SPARC-63, D329): byte probe of the kdp fragment (plan 990.5, rows sparc-249/250): text [0xf0094288,
0xf00947cc) 1348 B, 16 entries (14 external _kdp_* functions and two unnamed statics at 0xf009444c/0xf009450c, 192 B each), the __data
0xf0112880 (original interval 32 B: "kdp panic: %s\\n" and two empty strings at 16 and 24, no symbol, the rest zero), the __TEXT,__const
0xf00f4e68 (352 zero bytes: a 76-B and a 272-B zero constant at 0 and 80) and the __bss 0xf0131268 of 512 B (one local static, no image
symbol).  One unit, form K1: scratch/p993/iter/pNN/kdp_machdep.c (written from the original bytes; Darwin 0.1 machdep/ppc/kdp_machdep.c and
the 07 x86 file read for structure only, D024/D329) added at src/machdep/sparc/ to a copy of m3p992-stage and compiled with the plan 947
SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p993-sparc-pNN.  Judged as plan 980 with
the plan 993.4 amendments: sections exactly __TEXT,__text, __TEXT,__const (regular), __DATA,__data (regular) and __DATA,__bss (zero-fill);
text definitions = the 16 entries at their relative places (the two statics local, the others external); one local __bss definition at 0
named _rdpPrintfBuf or _rdpPrintfBuf.<n>; no __data/__const definition; no relocation in __data, __const or __bss; others external
undefined (value 0) or COMMON with an original name; local names not image names; no external relocation designating a local; alignment of
the pinned places; the relocation-aware data check of __data (three strings) and of __const (352 bytes = the original); empty -M and
compile stderr; l1_sparc with the four sections pinned (only the text counted as given by symbol).  A user-pinned zero-fill __bss is never
verified by l1, so the expected outcome is 'text, data and const supported, bss unverified': l1 reasons exactly ['__DATA,__bss: unverified'],
_kdp_printf the only MATCH_UNVERIFIED function (only the __bss unverified), the other 15 text functions and the __TEXT,__const pseudo
function '<section start>' MATCH.  'supported' only with OBJECT_MATCH.  07 unchanged; SPARC only; nothing is accepted here.  The file,
static and variable names are provisional; whether _kdp_printf belongs to the same file and the __bss extent are not decided.
  python3 10_tools/reconstruction/m4_sparc_kdpm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p992-stage'
BASE_SHA = '2a292e456a3f570b97f522aa78fe3af4729f05474eb5c6a0c6fd5b5ce0829883'   # = the plan 992 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p992/tools-post.txt'
REC992 = ('09_validation/reconstruction/m4-sparc-le-adopt-20261207.json', 'b8b066dd')
MAX_ITER = 12                                       # plan 993.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
LOCAL_TEXT = ['_kdp_getstate', '_kdp_setstate']    # the unnamed statics (no symbol in the original); provisional
FUNCS = [('_kdp_printf', 0xf0094288, 136), ('_kdp_exception', 0xf0094310, 176), ('_kdp_exception_ack', 0xf00943c0, 140),
         ('_kdp_getstate', 0xf009444c, 192), ('_kdp_setstate', 0xf009450c, 192), ('_kdp_machine_read_regs', 0xf00945cc, 84),
         ('_kdp_machine_write_regs', 0xf0094620, 52), ('_kdp_machine_hostinfo', 0xf0094654, 132), ('_kdp_panic', 0xf00946d8, 48),
         ('_kdp_reboot', 0xf0094708, 32), ('_kdp_intr_disbl', 0xf0094728, 28), ('_kdp_intr_enbl', 0xf0094744, 44),
         ('_kdp_en_send_pkt', 0xf0094770, 24), ('_kdp_en_recv_pkt', 0xf0094788, 28), ('_kdp_us_spin', 0xf00947a4, 20),
         ('_kdp_flush_cache', 0xf00947b8, 20)]
T0, T1 = 0xf0094288, 0xf00947cc
LEFT = ('_vol_check_set_poll', 0xf0094270, 24)
RIGHT = ('_miniMonReboot', 0xf00947cc)
DATA = 0xf0112880
ORIG_DATA_LEN = 32
DATA_SIZES = tuple(range(25, 33))
DRIGHT = ('_miniMonMDCommands', 0xf01128a0)
STRINGS = [(0, b'kdp panic: %s\n\x00'), (16, b'\x00'), (24, b'\x00')]
CONST = (0xf00f4e68, 352)
BSS = (0xf0131268, 512)
BSS_NAME = re.compile(r'^_rdpPrintfBuf(\.[0-9]+)?$')
BSS_USERS = ['_kdp_printf']
BSS_ONLY = ['__DATA,__bss: unverified']
PSEUDO = '<section start>'
STATUS_BSS = 'text, data and const supported, bss unverified'

U = collections.OrderedDict()
U['kdp'] = dict(key='K', rel='src/machdep/sparc/kdp_machdep.c', funcs=FUNCS, local_text=LOCAL_TEXT, neighbours=(LEFT, RIGHT))
UNIT = 'kdp'
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size')    # diagnostics, not gates


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p993-%s-stage' % vid(nn)
rid = lambda nn: 'm4p993-sparc-%s' % vid(nn)
cand = lambda nn: 'scratch/p993/iter/%s/kdp_machdep.c' % vid(nn)
out = lambda nn: 'P993%s__K__kdp.o' % vid(nn)
collect_path = lambda nn: 'scratch/p993/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p993/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p993/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_kdpm.py) ----
def commands_from(g1x_text, nn):
    """[dep, compile], [EXPECT]: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 980 loop, one unit)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    xl = MDC.sparc_x_line(m[0], out(nn))
    b = xl.split()
    assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
    w = list(b)
    w[w.index('-c') + 1] = 'src/' + U[UNIT]['rel']
    comp = ' '.join(w)
    assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
    dep = W.dep_line(comp)
    assert dep.split()[-2:] == ['-M', 'src/' + U[UNIT]['rel']]
    return [dep, comp], ['EXPECT ' + out(nn)]


def outputs_map(exps):
    return {1: exps[0].split()[1]}


def gates(ob, syms, original_names, image_names):
    """plan 993.4 amendment 2: MH_OBJECT, SPARC big-endian; sections exactly __TEXT,__text (1348), __TEXT,__const (CONST[1], regular),
    __DATA,__data (one of DATA_SIZES, regular) and __DATA,__bss (BSS[1], zero-fill); text definitions = FUNCS at their relative places
    (LOCAL_TEXT local, the others external); exactly one __bss definition, local, at 0, named by BSS_NAME; no __data or __const definition;
    no relocation in __data, __const or __bss; others only external undefined (value 0) or external COMMON whose name is an original defined
    symbol; no local definition carries an image symbol name and no external relocation designates a local; the pinned places are multiples
    of the section alignments; no duplicate names."""
    a0 = FUNCS[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__TEXT', '__const'), ('__DATA', '__data'), ('__DATA', '__bss')]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(FUNCS)
              and size[('__TEXT', '__const')] == CONST[1] and stype[('__TEXT', '__const')] == 0
              and size[('__DATA', '__data')] in DATA_SIZES and stype[('__DATA', '__data')] == 0
              and size[('__DATA', '__bss')] == BSS[1] and stype[('__DATA', '__bss')] == 1)
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    bdefs = [x for x in syms if x[1] == 'SECT' and x[2] == '__bss']
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    pins = {('__TEXT', '__text'): a0, ('__TEXT', '__const'): CONST[0], ('__DATA', '__data'): DATA, ('__DATA', '__bss'): BSS[0]}
    align_ok = all(k in pins and pins[k] % (1 << s['align']) == 0
                   for s in ob['sections'] for k in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in LOCAL_TEXT, a - a0) for n, a, s in FUNCS)
                        and len(bdefs) == 1 and bool(BSS_NAME.match(bdefs[0][0])) and bdefs[0][3] is False and bdefs[0][4] == 0
                        and not other_sect),
        no_data_relocs=all(ob_s.get('nreloc', 0) == 0 and not ob_s.get('relocs') for ob_s in ob['sections']
                           if (ob_s['segname'], ob_s['sectname']) in (('__TEXT', '__const'), ('__DATA', '__data'), ('__DATA', '__bss'))),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        align_ok=align_ok,
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS)


def reloc_mask(n, relocs):
    """byte mask of the relocation fields: every entry must be a non-pcrel 4-byte VANILLA (pointer word) inside the section."""
    m = bytearray(n)
    for r in relocs:
        a = r['address']
        assert r['type'] == 0 and r['length'] == 2 and not r['pcrel'] and 0 <= a and a + 4 <= n, r
        for j in range(4):
            m[a + j] = 1
    return m


def data_check(db, relocs, orig, strings, l1_data):
    """the plan 973/980 check: bytes outside the relocation fields = the original prefix, the strings in place (no relocation inside), the
    relocation fields by L1 (no byte difference, no reference that differs or is unverified, one L1 reference per relocation), the
    uncovered tail of the original interval zero."""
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


def data_check_k(db, relocs, orig, l1_data):
    """__data with the plan 993 expectations: the three strings, no relocation, the size one of DATA_SIZES, the original interval 32 B."""
    r = data_check(db, relocs, orig, STRINGS, l1_data)
    r['no_relocs'] = relocs == []
    r['size_ok'] = db is not None and len(db) in DATA_SIZES
    r['orig_len_ok'] = len(orig) == ORIG_DATA_LEN
    r['ok'] = bool(r['ok'] and r['no_relocs'] and r['size_ok'] and r['orig_len_ok'])
    return r


def const_check(cb, relocs, orig, l1_const):
    """__TEXT,__const: no relocation, exactly CONST[1] bytes, equal to the original interval (all zero there; plan 993.1)."""
    r = data_check(cb, relocs, orig, [], l1_const)
    r['no_relocs'] = relocs == []
    r['size_ok'] = cb is not None and len(cb) == CONST[1]
    r['orig_len_ok'] = len(orig) == CONST[1]
    r['ok'] = bool(r['ok'] and r['no_relocs'] and r['size_ok'] and r['orig_len_ok'])
    return r


def want_places():
    return {'__TEXT,__text': hex(FUNCS[0][1]), '__TEXT,__const': hex(CONST[0]), '__DATA,__data': hex(DATA), '__DATA,__bss': hex(BSS[0])}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, const_ok, stderr_empty, bss_relocs):
    """functions: l1 function entries [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified, data_sections}]
    incl. the __TEXT,__const pseudo function; plan 993.4 amendment 3."""
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', **none)
    if not dep_ok:
        return dict(status='preprocess failed', **none)
    if not compiled:
        return dict(status='compile failed', **none)
    if not gate_ok(g):
        return dict(status='gate', **none)
    a0 = FUNCS[0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in FUNCS]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    cf = [f for f in functions if f['section'] == '__TEXT,__const']
    of = [f for f in functions if f['section'] not in ('__TEXT,__text', '__TEXT,__const')]
    shape = (placements == want_places() and len(tf) == len(FUNCS) and not of
             and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want))
             and len(cf) == 1 and cf[0]['names'] == [PSEUDO] and cf[0]['range'] == [0, CONST[1]]
             and cf[0]['image_range'] == [CONST[0], CONST[0] + CONST[1]])
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    sup = (shape and clean and data_ok and const_ok and all(f['verdict'] == 'MATCH' for f in functions) and l1['verdict'] == 'OBJECT_MATCH'
           and l1['reasons'] == [] and stderr_empty is True)
    bss = False
    if not sup:
        def unv_ok(f):
            ds = f['data_sections']
            if f['verdict'] == 'MATCH':
                return all(v == 'ok' for v in ds.values()) and '__DATA,__bss' not in ds
            return (f['verdict'] == 'MATCH_UNVERIFIED' and ds.get('__DATA,__bss') == 'unverified'
                    and all(v == 'ok' for s, v in ds.items() if s != '__DATA,__bss'))
        users = sorted(f['names'][0] for f in tf if '__DATA,__bss' in f['data_sections'])
        unverified = sorted(f['names'][0] for f in functions if f['verdict'] != 'MATCH')
        bss = (shape and clean and data_ok and const_ok and all(unv_ok(f) for f in functions) and users == sorted(BSS_USERS)
               and unverified == sorted(BSS_USERS) and bss_relocs >= len(BSS_USERS) and l1['verdict'] == 'NOT_MATCH'
               and l1['reasons'] == BSS_ONLY and stderr_empty is True)
    return dict(status='supported' if sup else STATUS_BSS if bss else 'not supported',
                text_data_supported=sup or bss, bss_only_unverified=bss, supported=sup)


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC992[0]))
    assert sha(REC992[0]).startswith(REC992[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 992
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and U[UNIT]['rel'] not in w
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {U[UNIT]['rel']: sha(cand(nn))}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 1 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=993, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[UNIT]['rel']: cand(nn)})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and os.path.isfile(cand(nn)), st
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, U[UNIT]['rel'])
    assert not os.path.exists(d)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(cand(nn), d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=993, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={U[UNIT]['rel']: sha(cand(nn))},
                   sources={U[UNIT]['rel']: cand(nn)}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 1')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 993 (%s): the kdp byte-probe candidate (kdp_machdep.c, form K1) compiled for SPARC (the x86 G1X machdep.c line, '
                'source moved), from %s\n' % (vid(nn), stage(nn)))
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
    """the original (plan 993.2-3): the 16 entries at their addresses, contiguous, the statics with no section symbol at their address,
    exactly the 14 external names as section symbols inside [T0, T1); the left neighbour ending at T0 with nothing between, the right one at
    T1; the data interval: no section symbol inside, the three strings in place, every other byte zero, DRIGHT at its end; the const
    interval: all zero, no section symbol inside, the bytes right before and at its end non-zero; the bss interval: no section symbol."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    (ln, la, ls), (rn, ra) = LEFT, RIGHT
    ok = MDC.contiguous(FUNCS) and FUNCS[0][1] == T0 and FUNCS[-1][1] + FUNCS[-1][2] == T1 and len(FUNCS) == 16
    for n, a, s in FUNCS:
        ok = ok and ((not any(y['value'] == a for y in syms)) if n in LOCAL_TEXT else O.single(n) == a)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, s in FUNCS if n not in LOCAL_TEXT)
    ok = ok and all(y['ext'] for y in syms if T0 <= y['value'] < T1)
    ok = ok and O.single(ln) == la and la + ls == T0 and O.single(rn) == ra == T1 and not any(la < y['value'] < T0 for y in syms)
    d = O.img.read(DATA, ORIG_DATA_LEN)
    ok = ok and d is not None and all(d[k:k + len(s)] == s for k, s in STRINGS)
    cov = bytearray(ORIG_DATA_LEN)
    for k, s in STRINGS:
        for j in range(k, k + len(s)):
            cov[j] = 1
    ok = ok and all(cov[j] or d[j] == 0 for j in range(ORIG_DATA_LEN))
    ok = ok and not any(DATA <= y['value'] < DATA + ORIG_DATA_LEN for y in syms) and O.single(DRIGHT[0]) == DRIGHT[1] == DATA + ORIG_DATA_LEN
    c = O.img.read(CONST[0], CONST[1])
    ok = ok and c == bytes(CONST[1]) and not any(CONST[0] <= y['value'] < CONST[0] + CONST[1] for y in syms)
    ok = ok and O.img.read(CONST[0] - 1, 1) != b'\0' and O.img.read(CONST[0] + CONST[1], 1) != b'\0'
    ok = ok and not any(BSS[0] <= y['value'] < BSS[0] + BSS[1] for y in syms)
    return bool(ok)


def compare_unit(nn, O, base, status, run_ok, global_ok, original_names, image_names):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn), source_sha256=sha(cand(nn)))
    p = os.path.join(base, out(nn))
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '00.err'), 'rb').read()
    ce = open(os.path.join(base, '_log', '01.err'), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, global_ok, False, False, u['stderr_empty'], 0))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    g = gates(ob, syms, original_names, image_names)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in want_places().items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           unverified_why=f['refs_unverified'][:8], diff_offsets=f['diff_offsets'][:24], ref_diff_offsets=f['ref_diff_offsets'][:24],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    sec = lambda sg, sn: [s for s in ob['sections'] if (s['segname'], s['sectname']) == (sg, sn)]
    ds, cs = sec('__DATA', '__data'), sec('__TEXT', '__const')
    l1s = c.get('sections') or {}
    u['data'] = data_check_k(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                             O.img.read(DATA, ORIG_DATA_LEN), l1s.get('__DATA,__data'))
    u['const'] = const_check(d[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] if len(cs) == 1 else None, cs[0]['relocs'] if len(cs) == 1 else [],
                             O.img.read(CONST[0], CONST[1]), l1s.get('__TEXT,__const'))
    tsec = sec('__TEXT', '__text')[0]
    bidx = [s['index'] for s in sec('__DATA', '__bss')]
    u['bss_relocs'] = 0
    if bidx:                                                              # plan 963 form
        import sparc_reloc as R
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size'] for s in ob['sections']):
                u['bss_relocs'] += 1
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['const']['ok'], u['stderr_empty'],
                   u['bss_relocs']))
    return u


GLOBAL_KEYS = ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')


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
    S['previous_ok'] = sha(REC992[0]).startswith(REC992[1])
    S['global_ok'] = all(S[k] for k in GLOBAL_KEYS)
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict([(UNIT, compare_unit(nn, O, base, status, run_ok, S['global_ok'], original_names, image_names))])
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['supported'] = S['units'][UNIT]['supported'] is True
    S['text_data_supported'] = S['units'][UNIT]['text_data_supported'] is True
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC992[0], W.G1X_CMD, cand(nn)] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=993, decision=['D329'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_kdpm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes '
                          '(Darwin 0.1 ppc and the 07 x86 kdp_machdep.c read for structure only); the fragment (plan 990.5) is a ledger clue, not a proof '
                          'of the original file; whether _kdp_printf belongs to the same file is not decided; a user-pinned zero-fill __bss cannot be '
                          'verified by content and its 512-byte extent is a hypothesis; the file, static and variable names are provisional; a '
                          'supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    v = S['units'][UNIT]
    print(json.dumps(dict(global_checks=[S[k] for k in GLOBAL_KEYS], run_ok=run_ok, failed=failed, status=S['status'],
                          sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), const=v.get('const'), stderr_empty=v['stderr_empty'],
                          bss_relocs=v.get('bss_relocs'), gates={a: b for a, b in (v.get('gates') or {}).items()},
                          functions=[(f['names'], f['section'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                      f['ref_diff_offsets'], f['unverified_why']) for f in v.get('functions', []) if f['verdict'] != 'MATCH'],
                          stderr=v['stderr'][:1500]), indent=1))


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
