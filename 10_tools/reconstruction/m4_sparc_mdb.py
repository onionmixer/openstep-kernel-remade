#!/usr/bin/env python3
"""m4_sparc_mdb.py -- plan 949 (M4-SPARC-19, D263): byte probes of five small machine-dependent C units of the SPARC middle range
(kern_machdep, vm_machdep _pagemove, in_cksum, mem, cons).  Iteration pNN: five candidate files scratch/p949/iter/pNN/<unit>.c replace
src/machdep/i386/<unit>.c in a copy of m3p948-stage (same paths), compiled with the plan 947 x lines (D183 kernel flags), one run
m4p949-sparc-pNN.  Judged like plan 947 plus a __DATA,__data section for mem and in_cksum pinned at its original address (plan 934 form:
allowed sizes, the local _sccsid at data offset 0 for in_cksum).  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_mdb.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m4_sparc_mdc as MDC
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p948-stage'
BASE_SHA = 'b1bd5e6b77dc9c0847e77319e55e424a70c16f7264cee088c903a031eb559abf'
FP_BASE = '08_build/artifacts/m3p948/tools-post.txt'
MAX_ITER = 8
NAMES = ('kern_machdep', 'vm_machdep', 'in_cksum', 'mem', 'cons')               # in the plan 947 unit order
UNITS = [(u, k, f) for u, k, f in MDC.UNITS if u in NAMES]
DATA = {'mem': (0xf011dd18, (5, 8)), 'in_cksum': (0xf01134e8, (76, 80))}        # (original address, allowed sizes); plan 949.1
LOCAL = {'in_cksum': [('_sccsid', 'SECT', '__data', False, 0)]}
SRC = lambda unit: 'src/machdep/i386/%s.c' % unit
MH_OBJECT = 1


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


def stage(nn):
    return '08_build/runs/tools/m4p949-%s-stage' % vid(nn)


def rid(nn):
    return 'm4p949-sparc-%s' % vid(nn)


def cand(nn, unit):
    return 'scratch/p949/iter/%s/%s.c' % (vid(nn), unit)


def out(nn, key, unit):
    return 'P949%s__%s__%s.o' % (vid(nn), key, unit)


def collect_path(nn):
    return 'scratch/p949/collect-%s.out' % vid(nn)


def fp(nn):
    return ('08_build/artifacts/m4p949/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p949/%s-tools-post.txt' % vid(nn))


# ---- pure parts (tested by test_m4_sparc_mdb.py) ----
def gates(ob, syms, funcs, data, local, original_names):
    """MH_OBJECT, SPARC big-endian; sections exactly __TEXT,__text (original size) and, for a data unit, one ordinary __DATA,__data of an
    allowed size; text definitions = the original names at their relative places, data definitions = the allowed local symbols; others only
    external undefined (value 0) or external COMMON whose name is an original defined symbol; no duplicate names."""
    a0 = funcs[0][1]
    secs = [(s['segname'], s['sectname']) for s in ob['sections']]
    size = {(s['segname'], s['sectname']): s['size'] for s in ob['sections']}
    flags = {(s['segname'], s['sectname']): s.get('flags', 0) & 0xff for s in ob['sections']}
    want_secs = [('__TEXT', '__text')] + ([('__DATA', '__data')] if data else [])
    sec_ok = (sorted(secs) == sorted(want_secs) and len(secs) == len(want_secs) and size[('__TEXT', '__text')] == MDC.size_of(funcs)
              and (not data or (size[('__DATA', '__data')] in data[1] and flags[('__DATA', '__data')] == 0)))
    tdefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] == '__text')
    ddefs = sorted(x for x in syms if x[1] == 'SECT' and x[2] != '__text')
    rest = [x for x in syms if x[1] != 'SECT']
    names = [x[0] for x in syms]
    return collections.OrderedDict(
        mh_object=ob['filetype'] == MH_OBJECT,
        sparc_big_endian=ob['cputype'] == 14 and ob['endian'] in ('big', '>'),
        sections_ok=sec_ok,
        data_size=size.get(('__DATA', '__data')),
        definitions_ok=tdefs == sorted((n, 'SECT', '__text', True, a - a0) for n, a, s in funcs) and ddefs == sorted(local or []),
        others_ok=all((k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e and n in original_names) for n, k, ss, e, v in rest),
        unique_ok=len(names) == len(set(names)),
        commons=sorted(x[0] for x in rest if x[1] == 'COMMON'))


def gate_ok(g):
    return all(v for k, v in g.items() if k not in ('commons', 'data_size'))


def judge(run_ok, dep_ok, compiled, g, l1, placements, functions, funcs, data, global_ok):
    if not run_ok or not global_ok:
        return dict(status='invalid', supported=False)
    if not dep_ok:
        return dict(status='preprocess failed', supported=False)
    if not compiled:
        return dict(status='compile failed', supported=False)
    if not gate_ok(g):
        return dict(status='gate', supported=False)
    a0 = funcs[0][1]
    want_pl = {'__TEXT,__text': hex(a0)}
    if data:
        want_pl['__DATA,__data'] = hex(data[0])
    want = [(n, [a - a0, a - a0 + s], [a, a + s]) for n, a, s in funcs]
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    sup = (placements == want_pl and len(tf) == len(funcs)
           and all(n in f['names'] and f['range'] == wr and f['image_range'] == wi for f, (n, wr, wi) in zip(tf, want))
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
           and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [])
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def commands(nn):
    runs, exps = MDC.commands()
    idx = {u: j for j, (u, k, f) in enumerate(MDC.UNITS)}
    R, E = [], []
    for unit, key, funcs in UNITS:
        j = 2 * idx[unit]                                     # the x variant: -c src/src/machdep/i386/<unit>.c
        dep, comp = runs[2 * j], runs[2 * j + 1]
        assert ' -c src/%s ' % SRC(unit) in comp and comp.endswith(' -o stage/' + MDC.OUT('x', key, unit))
        c = comp[:-len(MDC.OUT('x', key, unit))] + out(nn, key, unit)
        R += [dep, c]
        E.append('EXPECT ' + out(nn, key, unit))
    assert len(R) == 10 and len(E) == 5
    return R, E


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 948
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']}, 'base stage differs from its manifest'
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    rep = {SRC(u): sha(cand(nn, u)) for u, k, f in UNITS}
    assert set(w) == set(bw) and sorted(k for k in bw if w[k] != bw[k]) == sorted(rep) and all(w[k] == h for k, h in rep.items())
    assert m == dict(plan=949, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), replaced=rep,
                     sources={SRC(u): cand(nn, u) for u, k, f in UNITS})
    return w


def cmd_stage(nn):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st), st
    for u, k, f in UNITS:
        assert os.path.isfile(cand(nn, u)), cand(nn, u)
    shutil.copytree(BASE, st, symlinks=False)
    rep = {}
    for u, k, f in UNITS:
        d = os.path.join(st, SRC(u))
        assert os.path.isfile(d)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
        rep[SRC(u)] = sha(d)
    json.dump(dict(plan=949, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, replaced=rep,
                   sources={SRC(u): cand(nn, u) for u, k, f in UNITS}), open(st + '.manifest.json', 'w'), indent=1)
    stage_check(nn)
    print('stage', st, 'replaced', len(rep))


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 949 (%s): the five candidate machine-dependent C files compiled for SPARC with the plan 947 x lines, from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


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
    outputs = {2 * k + 1: exps[k].split()[1] for k in range(len(exps))}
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
    S['original_ok'] = all(MDC.contiguous(f) and all(O.single(n) == a and O.extent(a) == s for n, a, s in f) for u, k, f in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, logs, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    R = collections.OrderedDict(run=rid(nn), published=pub, status=status, run_checks=chk, failed_commands={str(k): v for k, v in sorted(failed.items())}, logs=logs)
    U = collections.OrderedDict()
    for j, (unit, key, funcs) in enumerate(UNITS):
        u = collections.OrderedDict(source=cand(nn, unit), source_sha256=sha(cand(nn, unit)), index=[2 * j, 2 * j + 1])
        p = os.path.join(base, out(nn, key, unit))
        dep_ok = run_ok and status[2 * j][1] == '0'
        compiled = dep_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
        u['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:2000]
        u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:2000]
        data = DATA.get(unit)
        if compiled:
            ob = macho_obj.parse(open(p, 'rb').read())
            u['object'] = [p, sha(p)]
            u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
            syms = obj_symbols(ob)
            u['symbols'] = sorted(syms)
            g = gates(ob, syms, funcs, data, LOCAL.get(unit), orig_names)
            u['gates'] = g
            pin = {'__TEXT,__text': funcs[0][1]}
            if data:
                pin['__DATA,__data'] = data[0]
            has_text = any(s['sectname'] == '__text' and s['size'] for s in ob['sections'])
            if has_text:
                c = O.mod.compare(O.img, p, dict(pin), None, {'__TEXT,__text'})
                u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            else:
                u['l1'], u['placements'], u['functions'] = dict(verdict=None, reasons=['no __text']), {}, []
            u.update(judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], funcs, data, S['global_ok']))
            if not u['supported'] and g['mh_object'] and g['sparc_big_endian'] and has_text:
                fr = P.func_report(O, p, None)
                u['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                            refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
        else:
            u.update(judge(run_ok, dep_ok, False, None, None, None, None, funcs, data, S['global_ok']))
        U[unit] = u
    R['units'] = U
    S[vid(nn)] = R
    S['statuses'] = {k: v['status'] for k, v in U.items()}
    S['supported'] = [k for k, v in U.items() if v['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE] + list(fp(nn)) + [cand(nn, u) for u, k, f in UNITS] + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=949, decision='D263', iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are project text written from the '
                          'original bytes or adjusted 07 text; the unit boundaries are the plan 944 M2 key rows; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run=dict(published=pub, failed=R['failed_commands'], checks_ok=run_ok), statuses=S['statuses'],
                          supported=S['supported']), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'collect-ok':
        runs, exps = commands(a[1])
        st = os.path.join('08_build/runs', rid(a[1]), 'stage', '_log', 'status')
        status = [l.split() for l in open(st).read().splitlines()]
        failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
        outputs = {2 * k + 1: exps[k].split()[1] for k in range(len(exps))}
        ok = V.status_ok(status, len(runs)) and MDC.collect_ok(open(a[2]).read(), failed, outputs)
        print('failed commands', failed)
        sys.exit(0 if ok else 1)
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
