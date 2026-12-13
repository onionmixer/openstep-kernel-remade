#!/usr/bin/env python3
"""m4_sparc_pcbm.py -- plan 1007 (M4-SPARC-77, D345): byte probe of the pcb unit (rows sparc-296..303, plan 1006): text
[0xf009b9d8, 0xf009c0a8) 1,744 B, 24 entries (all external, no unnamed one), __data [0xf0117ad8, 0xf0117b08) 48 B = "pcb" (offset 0), four
zero bytes, "switch_context(), old == THREAD_NULL\n" (offset 8, 38 B with the NUL) and two zero bytes (46-48 B allowed); no external __data
definition and no pointer word in it.  The candidate is one head and one body (scratch/p1007/iter/pNN/parts/) composed into one unit pcb
(form P1), added at src/machdep/sparc/pcb.c to a copy of m3p1005-stage and compiled with the SPARC line of the x86 G1X machdep.c line
with the source moved there (-M and compile), one run m4p1007-sparc-pNN.  The unit is judged with the plan 1004 gates, data check, L1 and
judge unchanged (copied from m4_sparc_fsm.py, which is not changed): sections exactly __text and __data; text definitions = the 24
functions at their relative places; no external __data definition; local __data definitions allowed when not image names and inside the
section; other symbols only external undefined (value 0) or COMMON with a name defined in the original (COMMON sizes recorded, not
judged); no external relocation designating a local; every local or scattered relocation target inside its section; alignment of the
pinned places; no __data relocation; the __data bytes = the original; the uncovered tail zero; the length in 46..48; empty -M and compile
stderr; l1_sparc with the text and __data pinned: 'supported' on OBJECT_MATCH with every check above.  original_ok is rewritten for this
unit (plan 1007.2/1007.4).  07 unchanged; SPARC only; nothing is accepted here; structure, field and macro names are provisional and the
original file division (one file or more) is not decided here.
  python3 10_tools/reconstruction/m4_sparc_pcbm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p1005-stage'
BASE_SHA = '345b3c2b950c24e7e9688af33b2d66010e5ce5d722a6a82b644930606bb6291c'   # = the plan 1005 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p1005/tools-post.txt'
REC1005 = ('09_validation/reconstruction/m4-sparc-fs-adopt-20261212.json', '5b232208')
MAX_ITER = 15                                       # plan 1007.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'
T0, T1 = 0xf009b9d8, 0xf009c0a8
LEFT = ('_get_vik_rev_level', 0xf009b97c, 92)
RIGHT = '_pmap_allocate_mapping'
D0, D1 = 0xf0117ad8, 0xf0117b08
DATA_LEFT_BYTES = bytes.fromhex('0a00000000000000')      # [D0 - 8, D0): the end of row sparc-295's "\n" and zeros, no symbol (plan 1007.4)
DATA_RIGHT = '_level3_only'                              # the external symbol at D1 (plan 1007.4)
STR1 = b'pcb\0'
STR2 = b'switch_context(), old == THREAD_NULL\n\0'
HEAD = 'head.c'
MARK = '/* end of the shared head */\n'

# ---- the original facts (plan 1007.1; cross-checked against the image by original_ok) ----
B_DEFS = []
B_PTRS = []
B_STRS = [0, 8]


def _seq(a0, pairs):
    out, a = [], a0
    for n, s in pairs:
        out.append((n, a, s))
        a += s
    return out


BODY = collections.OrderedDict([
    ('B', dict(funcs=_seq(0xf009b9d8, [('_pcb_module_init', 52), ('_pcb_init', 64), ('_thread_setstatus', 76), ('_set_thread_state', 132), ('_set_thread_fpstate', 88), ('_thread_getstatus', 120), ('_get_thread_state', 64), ('_get_thread_fpstate', 100), ('_get_thread_state_flavor_list', 76), ('_thread_userstack', 84), ('_thread_entrypoint', 64), ('_thread_dup', 112), ('_pcb_terminate', 44), ('_pcb_synch', 72), ('_stack_attach', 60), ('_stack_detach', 20), ('_stack_handoff', 132), ('_switch_context', 168), ('_thread_bootstrap_return', 20), ('_thread_exception_return', 40), ('_thread_syscall_return', 44), ('_thread_set_syscall_return', 20), ('_start_initial_context', 80), ('_task_map_io_ports', 12)]),
               local_text=[],
               data=dict(addr=0xf0117ad8, orig=48, dmin=46, defs=B_DEFS, relocs=B_PTRS, strings=B_STRS))),
])
UNITS = collections.OrderedDict([                   # name: (key, bodies)
    ('pcb', ('B', ['B'])),
])
FORMS = collections.OrderedDict([('P1', ['pcb'])])
OK_STATUS = ('supported',)
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size', 'local_data')    # diagnostics, not gates


def spec(unit):
    """the unit's specification from its bodies: funcs, local_text, data (addr, orig, size range, defs, relocs, strings; offsets from the
    unit's data start; inner bodies keep their whole original interval, only the last body's tail may be short)."""
    key, bodies = UNITS[unit]
    B = [BODY[b] for b in bodies]
    funcs = [f for b in B for f in b['funcs']]
    assert MDC.contiguous(funcs)
    ds = [b['data'] for b in B]
    assert all(ds[k]['addr'] + ds[k]['orig'] == ds[k + 1]['addr'] for k in range(len(ds) - 1))
    assert all(d['dmin'] == d['orig'] for d in ds[:-1])
    a0 = ds[0]['addr']
    orig = sum(d['orig'] for d in ds)
    data = dict(addr=a0, orig=orig, size=(orig - ds[-1]['orig'] + ds[-1]['dmin'], orig),
                defs=sorted((n, True, d['addr'] - a0 + o) for d in ds for n, o in d['defs']),
                relocs=sorted(d['addr'] - a0 + o for d in ds for o in d['relocs']),
                strings=sorted(d['addr'] - a0 + o for d in ds for o in d['strings']))
    return dict(key=key, bodies=bodies, funcs=funcs, local_text=[n for b in B for n in b['local_text']], data=data)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p1007-%s-stage' % vid(nn)
rid = lambda nn: 'm4p1007-sparc-%s' % vid(nn)
rel = lambda u: 'src/machdep/sparc/%s.c' % u
part = lambda nn, b: 'scratch/p1007/iter/%s/parts/%s' % (vid(nn), HEAD if b == HEAD else b + '.body')
cand = lambda nn, u: 'scratch/p1007/iter/%s/%s.c' % (vid(nn), u)
out = lambda nn, u: 'P1007%s__%s__%s.o' % (vid(nn), UNITS[u][0], u)
collect_path = lambda nn: 'scratch/p1007/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p1007/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p1007/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_pcbm.py) ----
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
    funcs, a0, sd = s['funcs'], s['funcs'][0][1], s['data']
    secs = [(x['segname'], x['sectname']) for x in ob['sections']]
    size = {(x['segname'], x['sectname']): x['size'] for x in ob['sections']}
    stype = {(x['segname'], x['sectname']): x.get('flags', 0) & 0xff for x in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and stype[('__TEXT', '__text')] == 0 and stype[('__DATA', '__data')] == 0
              and sd['size'][0] <= size[('__DATA', '__data')] <= sd['size'][1])
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    dext = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and x[3])
    dloc = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__data' and not x[3])
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(x['sectname'], r['address']) for x in ob['sections'] for r in x.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    pins = {('__TEXT', '__text'): a0, ('__DATA', '__data'): sd['addr']}
    align_ok = all(k in pins and pins[k] % (1 << x['align']) == 0
                   for x in ob['sections'] for k in [(x['segname'], x['sectname'])]) if all('align' in x for x in ob['sections']) else False
    dsize = size.get(('__DATA', '__data'))
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=dsize,
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in s['local_text'], a - a0) for n, a, z in funcs)
                        and dext == sorted((n, 'SECT', '__data', True, o) for n, e, o in sd['defs'])
                        and dsize is not None and all(0 <= x[4] < dsize for x in dloc) and not other_sect),
        local_data=sorted((x[4], x[0]) for x in dloc),
        data_reloc_addrs=(len(ds) == 1 and sorted(r_['address'] for r_ in ds[0].get('relocs', [])) == sd['relocs']
                          and ds[0].get('nreloc', 0) == len(sd['relocs'])),
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        targets_inside=all(t[5] for t in targets),
        align_ok=align_ok,
        others_ok=all(e and n in original_names and ((k == 'UNDF' and v == 0) or k == 'COMMON') for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted((x[0], x[4]) for x in rest if x[1] == 'COMMON'),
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
    """bytes outside the relocation fields = the original prefix; the unit's strings start at their offsets, not in a relocation field,
    after a NUL or right after a relocation field (plan 1004.4: a string may follow a pointer word); relocation addresses exactly the
    unit's; the relocation fields by L1 (no byte difference, no reference that differs or is unverified, one L1 reference per relocation);
    the uncovered tail of the original interval zero; the length in the unit's range; the original interval length."""
    s = spec(unit)['data']
    if db is None:
        return dict(ok=False, length=None)
    try:
        m = reloc_mask(len(db), relocs)
    except AssertionError:
        return dict(ok=False, length=len(db), relocs=len(relocs), reloc_shape=False)
    fits = len(db) <= len(orig)
    masked = fits and all(m[j] or db[j] == orig[j] for j in range(len(db)))
    content = all(k < len(db) and not m[k] and orig[k] != 0 and (k == 0 or orig[k - 1] == 0 or m[k - 1]) for k in s['strings'])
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
    return {'__TEXT,__text': hex(s['funcs'][0][1]), '__DATA,__data': hex(s['data']['addr'])}


def judge(unit, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    """the plan 999 judge without a __bss: 'supported' only on OBJECT_MATCH with clean entries, the data check and empty stderr."""
    none = dict(supported=False)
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
    return dict(status='supported' if sup else 'not supported', supported=sup)


def forms_of(statuses):
    return collections.OrderedDict((f, all(statuses.get(u) in OK_STATUS for u in us)) for f, us in FORMS.items())


def string_starts(d, ptr):
    """plan 1004.4: maximal printable runs (32..126, 9, 10) of two or more characters ended by NUL, not overlapping a pointer word,
    starting at 0, after a NUL or right after a pointer word (offsets into d; ptr = pointer-word offsets)."""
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
        ok_start = i == 0 or d[i - 1] == 0 or pm[i - 1]
        j = i
        while j < len(d) and not pm[j] and pr(d[j]):
            j += 1
        if ok_start and j - i >= 2 and j < len(d) and d[j] == 0 and not pm[j]:
            st.append(i)
        i = j
    return st


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC1005[0]))
    assert sha(REC1005[0]).startswith(REC1005[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 1005
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(rel(u) not in w for u in UNITS)
    return w


def unit_text(nn, u):
    return compose(open(part(nn, HEAD), encoding='latin1').read(), [open(part(nn, b), encoding='latin1').read() for b in UNITS[u][1]])


def cand_texts_ok(nn):
    return all(open(cand(nn, u), encoding='latin1').read() == unit_text(nn, u) for u in UNITS)


def manifest_of(nn):
    return dict(plan=1007, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added={rel(u): sha(cand(nn, u)) for u in UNITS},
                sources={rel(u): cand(nn, u) for u in UNITS}, parts={b: sha(part(nn, b)) for b in [HEAD] + list(BODY)})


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
    for u in UNITS:                                                    # the unit, composed (plan 1007.2)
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
        f.write('# plan 1007 (%s): the pcb byte-probe unit (pcb) compiled for SPARC '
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
    """the original (plan 1007.1/1007.4): the 24 functions at their addresses, contiguous from T0 to T1, exactly these 24 names as section
    symbols inside [T0, T1), all external, one name per address; _get_vik_rev_level ends at T0, _pmap_allocate_mapping at T1; no section
    symbol inside [D0 - 8, D1), the 8 bytes before D0 = DATA_LEFT_BYTES, _level3_only at D1; the data = STR1, four zero bytes, STR2, two zero
    bytes; no pointer-shaped word in [D0, D1); the string starts (string_starts) exactly the body's strings."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    allf = [f for b in BODY.values() for f in b['funcs']]
    ok = MDC.contiguous(allf) and allf[0][1] == T0 and allf[-1][1] + allf[-1][2] == T1 and len(allf) == 24
    ok = ok and all(O.single(n) == a for n, a, z in allf)
    inside = [y for y in syms if T0 <= y['value'] < T1]
    ok = ok and sorted(y['name'] for y in inside) == sorted(n for n, a, z in allf) and len(inside) == 24 and all(y['ext'] for y in inside)
    ok = ok and len({y['value'] for y in inside}) == 24
    ok = ok and O.single(LEFT[0]) == LEFT[1] and LEFT[1] + LEFT[2] == T0 and O.single(RIGHT) == T1
    ok = ok and not any(LEFT[1] < y['value'] < T0 for y in syms)
    d = BODY['B']['data']
    ok = ok and d['addr'] == D0 and d['addr'] + d['orig'] == D1
    ok = ok and not any(D0 - 8 <= y['value'] < D1 for y in syms) and O.img.read(D0 - 8, 8) == DATA_LEFT_BYTES
    ok = ok and O.single(DATA_RIGHT) == D1
    b = O.img.read(D0, D1 - D0)
    ok = ok and b == STR1 + b'\0' * 4 + STR2 + b'\0' * 2 and len(b) == 48 and len(STR1) + 4 + len(STR2) == 46
    secs = O.img.o['sections']
    insec = lambda v: any(s_['addr'] <= v < s_['addr'] + s_['size'] for s_ in secs)
    ptr = [k for k in range(0, D1 - D0, 4) if insec(int.from_bytes(b[k:k + 4], 'big'))]
    ok = ok and ptr == [] == d['relocs'] and d['defs'] == []
    ok = ok and string_starts(b, ptr) == d['strings'] == [0, 8]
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
        u.update(judge(unit, run_ok, dep_ok, False, None, None, None, None, global_ok, False, u['stderr_empty']))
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
    orig = O.img.read(s['data']['addr'], s['data']['orig'])
    u['data'] = data_check(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                           ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    if len(ds) == 1:                                                      # diagnostics: the first differing data offsets (outside relocations)
        db = d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']]
        try:
            m = reloc_mask(len(db), ds[0]['relocs'])
        except AssertionError:
            m = bytearray(len(db))
        u['data_diff_offsets'] = [k for k in range(min(len(db), len(orig))) if not m[k] and db[k] != orig[k]][:32]
        u['data_reloc_extra'] = sorted(set(r_['address'] for r_ in ds[0]['relocs']) - set(s['data']['relocs']))[:32]
        u['data_reloc_missing'] = sorted(set(s['data']['relocs']) - set(r_['address'] for r_ in ds[0]['relocs']))[:32]
    u.update(judge(unit, run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty']))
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
    S['previous_ok'] = sha(REC1005[0]).startswith(REC1005[1])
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
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC1005[0], W.G1X_CMD] + [part(nn, b) for b in [HEAD] + list(BODY)] + \
        [cand(nn, u) for u in UNITS] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=1007, decision=['D345'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_pcbm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged (machdep/sparc/thread.h too: the candidate '
                          'carries its own provisional types, as the accepted fpu.c); the candidate is written from the original bytes (the function '
                          'order of no reference pcb.c is this one); one file is probed, the original division is not decided by the bytes; '
                          '_blkclr and _bzero share one address, the spelling is not decided by the bytes; extern or tentative definitions of the '
                          'COMMON symbols are not decided by the bytes (COMMON sizes recorded, not judged); structure, field and macro names are '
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
