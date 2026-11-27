#!/usr/bin/env python3
"""m4_sparc_mdf.py -- plan 956 (M4-SPARC-26, D270): byte probes of the four small plan 955 units (next_table, next_exception, APM,
miniMonMachdep).  Iteration pNN: candidate files scratch/p956/iter/pNN/<unit>.c added at src/machdep/m68k/<unit>.c to a copy of m3p953-stage
(the plan 955 probe paths), compiled with the plan 955 lines (output renamed only), one run m4p956-sparc-pNN.  Judged with the plan 949 gates and
judge; miniMonMachdep is a data unit (__DATA,__data pinned at 0xf01128a0, 1-40 B, the external _miniMonMDCommands at 0) whose data must also hold
the string the original miniMonReboot passes (offset 16 within the section, a NUL).  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_mdf.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m4_sparc_mdc as MDC
import m4_sparc_mdb as MDB
import m4_sparc_mde as MDE
from m5_sparc_vmkern import obj_symbols

BASE, BASE_SHA = MDE.BASE, MDE.BASE_SHA
FP_BASE = '08_build/artifacts/m4p955/tools-post.txt'
MAX_ITER = 8
NAMES = ('next_table', 'next_exception', 'APM', 'miniMonMachdep')
UNITS = [u for u in MDE.UNITS if u[0] in NAMES]                  # (unit, 07 source, paired x86 source, 07 SHA, funcs)
DATA = {'miniMonMachdep': (0xf01128a0, tuple(range(1, 41)))}
LOCAL = {'miniMonMachdep': [('_miniMonMDCommands', 'SECT', '__data', True, 0)]}
STRING_AT = {'miniMonMachdep': 16}                                # the original miniMonReboot passes data+16 (plan 956.1)
REC955 = ('09_validation/reconstruction/m4-sparc-mde-955-20261127.json', 'e9d17bcc')
PATH = lambda unit: 'src/' + [u for u in UNITS if u[0] == unit][0][1]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p956-%s-stage' % vid(nn)
rid = lambda nn: 'm4p956-sparc-%s' % vid(nn)
cand = lambda nn, unit: 'scratch/p956/iter/%s/%s.c' % (vid(nn), unit)
out = lambda nn, key, unit: 'P956%s__%s__%s.o' % (vid(nn), key, unit)
collect_path = lambda nn: 'scratch/p956/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p956/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p956/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_mdf.py) ----
def commands_from(g1x_text, nn):
    runs, exps = MDE.commands_from(g1x_text)
    assert len(runs) == 10 and len(exps) == 5
    R, E = [], []
    for j, (unit, src, xsrc, h, funcs) in enumerate(MDE.UNITS):
        if unit not in NAMES:
            continue
        dep, comp = runs[2 * j], runs[2 * j + 1]
        o = exps[j].split()[1]
        key = o.split('__')[1]
        assert o == MDE.OUT(key, unit) and comp.endswith(' -o stage/' + o) and (' -c src/%s ' % ('src/' + src)) in comp
        c = comp[:-len(o)] + out(nn, key, unit)
        assert c.split()[:-1] == comp.split()[:-1]
        R += [dep, c]
        E.append('EXPECT ' + out(nn, key, unit))
    assert len(R) == 8 and len(E) == 4
    return R, E


def string_ok(unit, data_bytes):
    """the data section holds the string the original passes: at least STRING_AT + 1 bytes and a NUL at STRING_AT."""
    k = STRING_AT.get(unit)
    return True if k is None else (data_bytes is not None and len(data_bytes) > k and data_bytes[k] == 0)


# ---- file parts ----
def commands(nn):
    assert sha(MDE.W.G1X_CMD) == MDE.G1X_SHA
    return commands_from(open(MDE.W.G1X_CMD).read(), nn)


def stage_check(nn):
    bw = MDE.base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = {PATH(u): sha(cand(nn, u)) for u, s, x, h, f in UNITS}
    assert set(w) == set(bw) | set(added) and not (set(added) & set(bw)) and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert m == dict(plan=956, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={PATH(u): cand(nn, u) for u, s, x, h, f in UNITS})
    return w


def cmd_stage(nn):
    MDE.base_check()
    st = stage(nn)
    assert not os.path.exists(st), st
    for u, s, x, h, f in UNITS:
        assert os.path.isfile(cand(nn, u)), cand(nn, u)
    shutil.copytree(BASE, st, symlinks=False)
    for u, s, x, h, f in UNITS:
        d = os.path.join(st, PATH(u))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=956, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added={PATH(u): sha(cand(nn, u)) for u, s, x, h, f in UNITS},
                   sources={PATH(u): cand(nn, u) for u, s, x, h, f in UNITS}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(UNITS))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 956 (%s): the four small byte-probe candidates compiled for SPARC with the plan 955 lines, from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, MDE.outputs_map(exps))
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
    outputs = MDE.outputs_map(exps)
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed, outputs)
    logs = {k: dict(err=sha(os.path.join(base, '_log', '%02d.err' % k)), out=sha(os.path.join(base, '_log', '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, base, status, chk, logs, failed


def cmd_compare(nn, outp):
    import macho_obj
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
    S['original_ok'] = all(MDC.contiguous(f) and all(O.single(n) == a and O.extent(a) == s for n, a, s in f) for u, s_, x, h, f in UNITS) and \
        O.single('_miniMonMDCommands') == DATA['miniMonMachdep'][0] and O.img.read(DATA['miniMonMachdep'][0], 40) == b'\0' * 40
    S['previous_ok'] = sha(REC955[0]).startswith(REC955[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, logs, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    R = collections.OrderedDict(run=rid(nn), published=pub, status=status, run_checks=chk, failed_commands={str(k): v for k, v in sorted(failed.items())}, logs=logs)
    U = collections.OrderedDict()
    for j, (unit, src, xsrc, h, funcs) in enumerate(UNITS):
        o = exps[j].split()[1]
        u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)), index=[2 * j, 2 * j + 1])
        p = os.path.join(base, o)
        dep_ok = run_ok and status[2 * j][1] == '0'
        compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
        u['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:2000]
        u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:2000]
        data = DATA.get(unit)
        if compiled:
            d = open(p, 'rb').read()
            ob = macho_obj.parse(d)
            u['object'] = [p, sha(p)]
            u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
            syms = obj_symbols(ob)
            u['symbols'] = sorted(syms)
            g = MDB.gates(ob, syms, funcs, data, LOCAL.get(unit), orig_names)
            ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
            db = d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None
            u['string_ok'] = string_ok(unit, db)
            u['gates'] = g
            has_text = any(s['sectname'] == '__text' and s['size'] for s in ob['sections'])
            if has_text:
                pin = {'__TEXT,__text': funcs[0][1]}
                if data:
                    pin['__DATA,__data'] = data[0]
                c = O.mod.compare(O.img, p, pin, None, {'__TEXT,__text'})
                u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            else:
                u['l1'], u['placements'], u['functions'] = dict(verdict=None, reasons=['no __text']), {}, []
            u.update(MDB.judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], funcs, data, S['global_ok']))
            if u['supported'] and not u['string_ok']:
                u['status'], u['supported'] = 'not supported (string)', False
        else:
            u.update(MDB.judge(run_ok, dep_ok, False, None, None, None, None, funcs, data, S['global_ok']))
        U[unit] = u
    R['units'] = U
    S[vid(nn)] = R
    S['statuses'] = {k: v['status'] for k, v in U.items()}
    S['supported'] = [k for k, v in U.items() if v['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC955[0], MDE.W.G1X_CMD] + list(fp(nn)) + [cand(nn, u) for u, s, x, h, f in UNITS] + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=956, decision='D270', iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_mdf.py', 'm4_sparc_mde.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are 07 text adjusted to the original bytes or '
                          'text written from them; the unit boundaries are the plan 944 M2 key rows; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run=dict(published=pub, failed=R['failed_commands'], checks_ok=run_ok), statuses=S['statuses'], supported=S['supported'],
                          diag={k: (v.get('sections'), v.get('l1', {}) and v['l1'].get('verdict'), [(f['section'][-6:], f['verdict'], f['bytes']) for f in v.get('functions', [])],
                                    v.get('string_ok')) for k, v in U.items()}), indent=1))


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
