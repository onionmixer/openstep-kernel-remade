#!/usr/bin/env python3
"""m4_sparc_sgm.py -- plan 988 (M4-SPARC-58, D323): byte probe of the sendsig fragment (plan 985.5, row sparc-345): the 2 external
functions _sendsig and _sigreturn, text [0xf00aa484, 0xf00aa908) 1,156 B, and their __data [0xf011bff8, 0xf011c058) (two printf strings
of _sendsig, zeros after 0xf011c051).  One unit, src/machdep/sparc/unix_signal.c (provisional name and place), is added to a copy of
m3p987-stage and compiled with the plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile), one run
m4p988-sparc-pNN.  Judged with the plan 986 checks (m4_sparc_fbm.py, one unit, no forms): sections exactly __text and an ordinary __data;
the text definitions are the two functions at their relative places, both external; no external data definition; local data symbols
recorded, none with an image name; no __data relocation; external undefined symbols only with names defined in the original image, COMMON
only with original names; no external relocation designating a local; every local or scattered relocation target (the switch table words
of _sendsig included) inside its object section; alignment of the pinned places; the __data length 89..96 with the original's rest zero and
every byte equal to the original; L1 (__TEXT,__text and __DATA,__data at the original places) OBJECT_MATCH with both functions MATCH; the -M
and compile stderr empty (recorded separately as 'stderr').  07 unchanged; SPARC only; nothing is accepted here.  The file, structure,
field and variable names are provisional; the original file division (x86 unix_signal.c also holds machine_exception, SPARC plan 957 has it
in next_exception.c) is not decided by this probe.
  python3 10_tools/reconstruction/m4_sparc_sgm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p987-stage'
BASE_SHA = '31266606f375ba3f20605febebf5d1bf7c38a9d78427a015c212d4a026dd7485'   # = the plan 987 record's pin (asserted in base_sha)
G1X_SHA = FBM.G1X_SHA
FP_BASE = '08_build/artifacts/m3p987/tools-post.txt'
REC987 = ('09_validation/reconstruction/m4-sparc-fb-adopt-20261207.json', 'b9977233')
MAX_ITER = 12                                       # plan 988.2
X86_SRC = FBM.X86_SRC
X86_OUT = FBM.X86_OUT
FUNCS = [('_sendsig', 0xf00aa484, 788), ('_sigreturn', 0xf00aa798, 368)]
T0, T1 = 0xf00aa484, 0xf00aa908
D0, D1 = 0xf011bff8, 0xf011c058                     # the fragment's data interval (plan 988.1); content ends at 0xf011c051
LEFT = ('_bfree', 0xf00aa474)
RIGHT = '_machine_exception'
STRINGS = [(0xf011bff8, b'sendsig: bad signal stack pid=%d, sig=%d\n\0'), (0xf011c028, b'sigsp = 0x%x, action = 0x%x, upc = 0x%x\n\0')]
ZEROS = [(0xf011c022, 0xf011c028), (0xf011c051, 0xf011c058)]
SWITCH = (0xf00aa710, [0xf00aa730, 0xf00aa750, 0xf00aa750, 0xf00aa730, 0xf00aa730, 0xf00aa750, 0xf00aa730, 0xf00aa730])   # signals 4..11

U = collections.OrderedDict([
    ('unix_signal', dict(key='G', rel='src/machdep/sparc/unix_signal.c', funcs=FUNCS, data=D0, dmin=89, dmax=96, data_defs=[], ptrs=[],
                         ptr_text={})),
])
UNIT = 'unix_signal'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p988-%s-stage' % vid(nn)
rid = lambda nn: 'm4p988-sparc-%s' % vid(nn)
cand = lambda nn, u: 'scratch/p988/iter/%s/%s' % (vid(nn), os.path.basename(U[u]['rel']))
out = lambda nn, u: 'P988%s__%s__%s.o' % (vid(nn), U[u]['key'], u)
collect_path = lambda nn: 'scratch/p988/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p988/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p988/%s-tools-post.txt' % vid(nn))


class _FbmView:
    """FBM's pure judgement functions read FBM.U[u]; the unit is lent to them under its own name for the call only."""
    def __enter__(self):
        assert UNIT not in FBM.U
        FBM.U[UNIT] = U[UNIT]
        return FBM

    def __exit__(self, *a):
        del FBM.U[UNIT]


# ---- pure parts (tested by test_m4_sparc_sgm.py) ----
def commands_from(g1x_text, nn):
    """[dep, compile], [EXPECT]: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 986 loop, one unit)."""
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
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


def gates(ob, syms, defined_names, image_names, targets):
    with _FbmView() as F:
        return F.gates(ob, syms, UNIT, defined_names, image_names, targets)


def data_check(db, relocs, orig, l1_data):
    with _FbmView() as F:
        return F.data_check(UNIT, db, relocs, orig, l1_data)


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    with _FbmView() as F:
        return F.judge(UNIT, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty)


def want_places():
    with _FbmView() as F:
        return F.want_places(UNIT)


def switch_words(text_bytes, base):
    """the 8 words of the original switch table read from the original text bytes starting at base."""
    o = SWITCH[0] - base
    return [int.from_bytes(text_bytes[o + 4 * k:o + 4 * k + 4], 'big') for k in range(8)]


# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC987[0]))
    assert sha(REC987[0]).startswith(REC987[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 987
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
    assert m == dict(plan=988, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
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
    json.dump(dict(plan=988, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added=added_of(nn),
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(U))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 988 (%s): the sendsig byte-probe candidate (unix_signal.c: _sendsig, _sigreturn) compiled for SPARC '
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
    """the original (plan 988.1, as amended in 988.4): the two functions at their addresses, contiguous, exactly their external names as section
    symbols inside [T0, T1), _bfree at LEFT and nothing between it and T0 but itself, _machine_exception at T1; the switch table words; the data
    interval: no image symbol inside [D0, D1), the two strings at their places, no aligned word pointing into any image section, the ZEROS
    intervals zero."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    f = FUNCS
    ok = MDC.contiguous(f) and f[0][1] == T0 and f[-1][1] + f[-1][2] == T1 and len(f) == 2
    ok = ok and all(O.single(n) == a for n, a, s in f)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, s in f)
    ok = ok and all(y['ext'] for y in syms if T0 <= y['value'] < T1)
    ok = ok and O.single(LEFT[0]) == LEFT[1] and not any(LEFT[1] < y['value'] < T0 for y in syms) and O.single(RIGHT) == T1
    ok = ok and switch_words(O.img.read(T0, T1 - T0), T0) == SWITCH[1]
    ok = ok and not any(D0 <= y['value'] < D1 for y in syms)
    ok = ok and all(O.img.read(a, len(s)) == s for a, s in STRINGS)
    secs = O.img.o['sections']
    d = O.img.read(D0, D1 - D0)
    word = lambda k: int.from_bytes(d[k:k + 4], 'big')
    ok = ok and not any(any(s['addr'] <= word(k) < s['addr'] + s['size'] for s in secs) for k in range(0, D1 - D0, 4))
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
        s.update(judge(run_ok, dep_ok, False, None, None, None, None, global_ok, False, s['stderr_empty']))
        return s
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    s['object'] = [p, sha(p)]
    s['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    s['symbols'] = sorted(syms)
    tg = FBM.reloc_targets(ob, d)
    s['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(ob, syms, defined_names, image_names, tg)
    s['gates'] = g
    places = {k: int(v, 16) for k, v in want_places().items()}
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
    s['data'] = data_check(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                           O.img.read(unit['data'], unit['dmax']), l1d)
    s.update(judge(run_ok, dep_ok, True, g, s['l1'], s['placements'], s['functions'], global_ok, s['data']['ok'], s['stderr_empty']))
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
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    S['previous_ok'] = sha(REC987[0]).startswith(REC987[1])
    gk = ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')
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
    S['supported'] = S['status'][UNIT] == 'supported'
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC987[0], W.G1X_CMD] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=988, decision=['D323'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_sgm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes; '
                          'the fragment (plan 985.5) is a ledger clue, not a proof of the original files; the file name and place, the structure, field '
                          'and variable names are provisional; the file division against machine_exception is not decided; a supported probe is not an '
                          'acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in gk], run_ok=run_ok, failed=failed, status=S['status']), indent=1))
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
