#!/usr/bin/env python3
"""m4_sparc_scm.py -- plan 976 (M4-SPARC-46, D296, D297): byte probe of two small units of the scsi_control.c group (plan 975):
C1 scsi_control (_scsi_ifgetcap, _scsi_ifsetcap, _scsi_abort, _scsi_reset; text [0xf00b86a0, 0xf00b872c); __data 0xf011f1b0 = the
scsi_control.c SCCS string, 36 B, then 4 zero bytes) and T1 scsi_transport (_pkt_transport; text [0xf00b949c, 0xf00b94bc); __data 0xf011f9c8 =
the scsi_transport.c SCCS string, 38 B, then 2 zero bytes).  The two units are not adjacent; each has its own pair of neighbours.
Iteration pNN: the candidates scratch/p976/iter/pNN/{scsi_control,scsi_transport}.c added at src/bsd/dev/sparc/ to a copy of m3p974-stage,
compiled with the plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run m4p976-sparc-pNN.
Judged by unit (plan 963 form with plans 965.6/967.3 and D297): sections exactly __text and one ordinary __data of the given sizes, the
definitions (the external functions and the local _sccsid at __data 0), no relocation in any section, no undefined or common symbol, local
names not image names, the pinned places multiples of the section alignments, the __data = the original prefix with the SCCS string at 0 and
a zero uncovered tail, empty -M and compile stderr (whole files), l1_sparc with the text and the data pinned.  Written on the plan 963 tool
m4_sparc_ksm.py (its difference: scratch/p976/scm-vs-ksm.diff).  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_scm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p974-stage'
BASE_SHA = '247cad62e656e01c8ac87db0fc602c1bbd9ecce3870f7bc485ffe6c69c61dc6c'   # = the plan 974 record's pin (asserted in base_sha)
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p974/tools-post.txt'
REC974 = ('09_validation/reconstruction/m4-sparc-za-adopt-20261204.json', '703fa135')
MAX_ITER = 8                                        # plan 976.2
X86_SRC = 'src/src/machdep/i386/machdep.c'
X86_OUT = 'stage/L2_342__machdep.o'

U = collections.OrderedDict()
U['scsi_control'] = dict(
    key='C1', rel='src/bsd/dev/sparc/scsi_control.c',
    funcs=[('_scsi_ifgetcap', 0xf00b86a0, 36), ('_scsi_ifsetcap', 0xf00b86c4, 40), ('_scsi_abort', 0xf00b86ec, 32), ('_scsi_reset', 0xf00b870c, 32)],
    local_text=[],
    neighbours=(('_scsi_slave', 0xf00b8454, 588), ('_scsi_resalloc', 0xf00b872c)),
    data=(0xf011f1b0, (36,)), orig_data_len=40,
    data_defs=[('_sccsid', 'SECT', '__data', False, 0)],
    before=bytes.fromhex('756e2025640a0000'), after=bytes.fromhex('f011f380f011f370'),
    content=[(0, b'@(#)scsi_control.c 1.2 89/03/24 SMI\0')])
U['scsi_transport'] = dict(
    key='T1', rel='src/bsd/dev/sparc/scsi_transport.c',
    funcs=[('_pkt_transport', 0xf00b949c, 32)],
    local_text=[],
    neighbours=(('_scsi_cmd_decode', 0xf00b9434, 104), ('_espdmaidentify', 0xf00b94bc)),
    data=(0xf011f9c8, (38,)), orig_data_len=40,
    data_defs=[('_sccsid', 'SECT', '__data', False, 0)],
    before=bytes.fromhex('7825783e00000000'), after=bytes.fromhex('00000001f00b94bc'),
    content=[(0, b'@(#)scsi_transport.c 1.2 89/03/24 SMI\0')])
MH_OBJECT = 1
LIST_KEYS = ('commons', 'undefined', 'data_size')    # diagnostics, not gates


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p976-%s-stage' % vid(nn)
rid = lambda nn: 'm4p976-sparc-%s' % vid(nn)
cand = lambda nn, unit: 'scratch/p976/iter/%s/%s.c' % (vid(nn), unit)
out = lambda nn, unit: 'P976%s__%s__%s.o' % (vid(nn), U[unit]['key'], unit)
collect_path = lambda nn: 'scratch/p976/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p976/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p976/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_scm.py) ----
def commands_from(g1x_text, nn):
    """[dep C1, compile C1, dep T1, compile T1], [EXPECT C1, EXPECT T1]: the SPARC line of the x86 G1X machdep.c line, source moved."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    R, E = [], []
    for unit in U:
        xl = MDC.sparc_x_line(m[0], out(nn, unit))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + U[unit]['rel']
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + U[unit]['rel']]
        R += [dep, comp]
        E.append('EXPECT ' + out(nn, unit))
    return R, E


def gates(ob, syms, unit, image_names):
    """MH_OBJECT, SPARC big-endian; sections exactly __text (original size) and one ordinary __data of an allowed size; text definitions =
    the original names at their relative places (external); data definitions = data_defs exactly (the local _sccsid at 0); no relocation in
    any section; no symbol other than these section definitions (no undefined, no common); no local definition carries an image symbol
    name and no external relocation designates one (plan 965.6); the pinned places are multiples of the section alignments; no duplicate
    names."""
    u = U[unit]
    funcs = u['funcs']
    a0 = funcs[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    stype = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want = [('__TEXT', '__text'), ('__DATA', '__data')]
    sec_ok = (sorted(secs) == sorted(want) and len(secs) == len(want) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and size[('__DATA', '__data')] in u['data'][1] and stype[('__DATA', '__data')] == 0)
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] in ('__data', '__bss'))
    other_sect = [x for x in syms if x[1] == 'SECT' and x[2] not in ('__text', '__data', '__bss')]
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    lidx = [i for i, y in enumerate(ob.get('symbols', [])) if not y['stab'] and y['kind'] == 'SECT' and not y['ext']]
    lnames = [x[0] for x in syms if x[1] == 'SECT' and not x[3]]
    ext_to_local = [(s['sectname'], r['address']) for s in ob['sections'] for r in s.get('relocs', [])
                    if not r.get('scattered') and r.get('extern') and r['symbolnum'] in lidx]
    pins = {('__TEXT', '__text'): a0, ('__DATA', '__data'): u['data'][0]}
    align_ok = all(k in pins and pins[k] % (1 << s['align']) == 0
                   for s in ob['sections'] for k in [(s['segname'], s['sectname'])]) if all('align' in s for s in ob['sections']) else False
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=(tdefs == sorted((n, 'SECT', '__text', n not in u['local_text'], a - a0) for n, a, s in funcs)
                        and ddefs == sorted(u['data_defs']) and not other_sect),
        no_relocations=all(s.get('nreloc', 0) == 0 and not s.get('relocs') for s in ob['sections']),
        no_other_symbols=not rest,
        local_names_ok=not any(n in image_names for n in lnames),
        no_extern_to_local=len(lidx) == len(lnames) and not ext_to_local,
        align_ok=align_ok,
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'),
        undefined=sorted(x[0] for x in rest if x[1] == 'UNDF'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in LIST_KEYS)


def data_check(unit, db, orig):
    """the object's __data against the original interval: the listed contents in place, the bytes = the original's prefix, the uncovered
    tail of the original interval zero (plan 976.4)."""
    if db is None:
        return dict(ok=False, length=None)
    content = all(db[k:k + len(s)] == s for k, s in U[unit]['content'])
    prefix = len(db) <= len(orig) and db == orig[:len(db)]
    uz = prefix and orig[len(db):] == b'\0' * (len(orig) - len(db))
    return dict(ok=bool(content and prefix and uz), length=len(db), content=content, prefix=prefix, uncovered=len(orig) - len(db) if prefix else None,
                uncovered_zero=bool(uz))


def want_places(unit):
    u = U[unit]
    return {'__TEXT,__text': hex(u['funcs'][0][1]), '__DATA,__data': hex(u['data'][0])}


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, unit, global_ok, data_ok, stderr_empty):
    """functions: [{names, section, range, image_range, verdict, bytes, refs_differ, refs_unverified}]; stderr_empty: the -M and the compile
    stderr files are both empty (plan 967.3)."""
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not dep_ok:
        return dict(status='preprocess failed', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not gate_ok(g):
        return dict(status='gate', supported=False)
    u = U[unit]
    a0 = u['funcs'][0][1]
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in u['funcs']]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    shape = (placements == want_places(unit) and len(tf) == len(u['funcs'])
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
    r = json.load(open(REC974[0]))
    assert sha(REC974[0]).startswith(REC974[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 974
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and all(U[u]['rel'] not in w for u in U)
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {U[u]['rel']: sha(cand(nn, u)) for u in U}
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + 2 and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=976, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[u]['rel']: cand(nn, u) for u in U})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and all(os.path.isfile(cand(nn, u)) for u in U), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in U:
        d = os.path.join(st, U[u]['rel'])
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=976, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={U[u]['rel']: sha(cand(nn, u)) for u in U},
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added 2')


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 976 (%s): the scsi byte-probe candidates (C1 scsi_control, T1 scsi_transport) compiled for SPARC (the x86 G1X machdep.c line, '
                'source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, {1: exps[0].split()[1], 3: exps[1].split()[1]})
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
                                                                                                   {1: exps[0].split()[1], 3: exps[1].split()[1]})
    return rdir, pub, base, status, chk, failed


def original_ok(O):
    """per unit (plan 976.1): the functions at their original addresses, contiguous, no other symbol inside the text; the left neighbour ends
    and the right neighbour starts at the unit's ends; the data interval: the SCCS string at 0, the rest zero, the bytes right before and
    right after as recorded, no symbol inside."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    ok = True
    for unit in U:
        u = U[unit]
        f = u['funcs']
        t0, t1 = f[0][1], f[-1][1] + f[-1][2]
        (ln, la, ls), (rn, ra) = u['neighbours']
        ok = ok and all(O.single(n) == a for n, a, s in f) and MDC.contiguous(f)
        ok = ok and sorted(y['name'] for y in syms if t0 <= y['value'] < t1) == sorted(n for n, a, s in f)
        ok = ok and O.single(ln) == la and la + ls == t0 and O.single(rn) == ra == t1
        ok = ok and not any(la < y['value'] < t0 for y in syms)
        d0, n = u['data'][0], u['orig_data_len']
        d = O.img.read(d0, n)
        c = u['content'][0][1]
        ok = ok and len(u['content']) == 1 and u['content'][0][0] == 0 and d[:len(c)] == c and d[len(c):] == bytes(n - len(c))
        ok = ok and O.img.read(d0 - 8, 8) == u['before'] and O.img.read(d0 + n, 8) == u['after']
        ok = ok and not any(d0 <= y['value'] < d0 + n for y in syms)
    return bool(ok)


def compare_unit(nn, unit, O, base, status, run_ok, global_ok, image_names, j):
    import macho_obj
    u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)))
    p = os.path.join(base, out(nn, unit))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    u['dep_stderr'] = de.decode('latin1')[:3000]
    u['stderr'] = ce.decode('latin1')[:3000]
    u['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        u.update(judge(run_ok, dep_ok, False, None, None, None, None, unit, global_ok, False, u['stderr_empty']))
        return u
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
    syms = obj_symbols(ob)
    u['symbols'] = sorted(syms)
    g = gates(ob, syms, unit, image_names)
    u['gates'] = g
    ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    orig_data = O.img.read(U[unit]['data'][0], U[unit]['orig_data_len'])
    u['data'] = data_check(unit, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, orig_data)
    places = {k: int(v, 16) for k, v in want_places(unit).items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['sections_l1'] = c.get('sections')
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16]) for f in c['functions']]
    u.update(judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], unit, global_ok, u['data']['ok'], u['stderr_empty']))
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
    S['previous_ok'] = sha(REC974[0]).startswith(REC974[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['units'] = collections.OrderedDict((unit, compare_unit(nn, unit, O, base, status, run_ok, S['global_ok'], image_names, j)) for j, unit in enumerate(U))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['supported'] = all(v['supported'] is True for v in S['units'].values())
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC974[0], W.G1X_CMD] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=976, decision=['D296', 'D297'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_scm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are written from the original bytes; '
                          'the units C1 and T1 (plan 975.2) are clues from the text references, the SCCS strings and the alignment, not a proof of the '
                          'original files; the owner of _scsi_slave is not decided; the structure and field names and the return type are provisional; '
                          'a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')], run_ok=run_ok, failed=failed,
                          supported=S['supported'],
                          units={k: dict(status=v['status'], sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'), stderr_empty=v['stderr_empty'],
                                         gates={a: b for a, b in (v.get('gates') or {}).items()},
                                         functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'])
                                                    for f in v.get('functions', [])], stderr=v['stderr'][:1500]) for k, v in S['units'].items()}), indent=1))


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
