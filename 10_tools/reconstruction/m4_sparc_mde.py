#!/usr/bin/env python3
"""m4_sparc_mde.py -- plan 955 (M4-SPARC-25, D269): probe of the five plan 954 whole-object-eligible files compiled unchanged for SPARC: the 07 m68k
files next_table.c, next_exception.c, APM.c, miniMonMachdep.c (added at src/machdep/m68k/ to a copy of m3p953-stage) and the 07 x86 unix_startup.c
(already in the stage).  Lines: the plan 947 rule (m4_sparc_mdc.sparc_x_line on the x86 G1X line of the paired x86 file), the m68k files with only
the -c source changed; -M + compile each, one run m4p955-sparc.  Judged with the plan 949 gates and judge (no data unit) and l1_sparc with __text
pinned at the first function; a gate failure still gets the L1 diagnosis.  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_mde.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_mdb as MDB
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p953-stage'
BASE_SHA = '8e36817ad80ef0f858fdf7e33f6a26fffe2eed80d005e015ba30d099b738c8db'    # plan 953 stage manifest
STAGE = '08_build/runs/tools/m4p955-stage'
G1X_SHA = 'deaee38697c45688608e96d58892df83eb6420bfb74ced3c90ecffb4a7335cf5'
FP_BASE = '08_build/artifacts/m3p953/tools-post.txt'
FP955 = ('08_build/artifacts/m4p955/tools-pre.txt', '08_build/artifacts/m4p955/tools-post.txt')
RID = 'm4p955-sparc'
COLLECT = 'scratch/p955/collect.out'
REC954 = ('09_validation/reconstruction/m4-sparc-m4cscope-954-20261127.json', 'b6efafd6')
# (unit, 07 source (under src/), paired x86 source of the line, 07 SHA, [(name, original address, original size)]); plan 955.1
UNITS = [('next_table', 'machdep/m68k/next_table.c', 'machdep/i386/machdep.c', '926e1db839efc6245fc7688547f676fe986897f8724bf0c75ef367c883e490ed',
          [('_machine_table_setokay', 0xf009a098, 12), ('_machine_table', 0xf009a0a4, 12)]),
         ('next_exception', 'machdep/m68k/next_exception.c', 'machdep/i386/unix_signal.c', '8605f15d93e4688527e54d866a40a96a1cea152722eb309bee31b5e3099e1d0c',
          [('_machine_exception', 0xf00aa908, 56)]),
         ('APM', 'machdep/m68k/APM.c', 'machdep/i386/APM_i386.c', 'dd1f283d3e496edaa65bf300337c4f7c6f0e271fd9b50d3a53e970479a08d0ac',
          [('_PMConnect', 0xf00948ac, 20), ('_PMDisconnect', 0xf00948c0, 12), ('_PMSetCpuState', 0xf00948cc, 12), ('_PMSetPowerState', 0xf00948d8, 20),
           ('_PMGetPowerEvent', 0xf00948ec, 20), ('_PMGetPowerStatus', 0xf0094900, 28), ('_PMSetPowerManagement', 0xf009491c, 12),
           ('_PMRestoreDefaults', 0xf0094928, 12), ('_PMUpdateClock', 0xf0094934, 12)]),
         ('miniMonMachdep', 'machdep/m68k/miniMonMachdep.c', 'machdep/i386/miniMonMachdep.c', '84084cad6cf522f0807c43124db11aa20322b2da9580762d49475725e1479177',
          [('_miniMonReboot', 0xf00947cc, 32), ('_miniMonHalt', 0xf00947ec, 20), ('_miniMonGdb', 0xf0094800, 20), ('_miniMonTryGetchar', 0xf0094814, 20),
           ('_miniMonGetchar', 0xf0094828, 108), ('_miniMonPutchar', 0xf0094894, 24)]),
         ('unix_startup', 'machdep/i386/unix_startup.c', 'machdep/i386/unix_startup.c', '7077a7a87a2c02918ad3078133369dabd9026e8039e7c3237c1c0dccc8c41a57',
          [('_startup_early', 0xf00aa940, 436), ('_startup', 0xf00aaaf4, 1048)])]
ADDED = [u for u in UNITS if '/m68k/' in u[1]]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


OUT = lambda key, unit: 'P955__%s__%s.o' % (key, unit)


# ---- pure parts (tested by test_m4_sparc_mde.py) ----
def unit_line(x86_line, src, xsrc, unit):
    """the SPARC compile line of one unit: the plan 947 x line of the paired x86 G1X line (output P955__<key>__<unit>.o), then only the -c source
    replaced by the 07 file when it differs.  Returns (line, key)."""
    w = x86_line.split()
    assert w[w.index('-c') + 1] == 'src/src/' + xsrc and w[-2] == '-o' and w[-1].startswith('stage/L2_') and w[-1].endswith('__%s.o' % os.path.basename(xsrc)[:-2])
    key = w[-1][len('stage/'):].split('__')[0]
    xl = MDC.sparc_x_line(x86_line, OUT(key, unit))
    a, b = w, xl.split()
    assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1], [i for i in range(len(a)) if a[i] != b[i]]
    if src != xsrc:
        old = ' -c src/src/%s ' % xsrc
        assert xl.count(old) == 1
        xl = xl.replace(old, ' -c src/src/%s ' % src)
    c = xl.split()
    want = [3, 35, len(a) - 1] if src == xsrc else [3, 35, a.index('-c') + 1, len(a) - 1]
    assert len(c) == len(a) and [i for i in range(len(a)) if a[i] != c[i]] == want, ([i for i in range(len(a)) if a[i] != c[i]], want)
    return xl, key


def commands_from(g1x_text):
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    runs, exps = [], []
    for unit, src, xsrc, h, funcs in UNITS:
        m = [l for l in G if (' -c src/src/%s ' % xsrc) in l]
        assert len(m) == 1, xsrc
        line, key = unit_line(m[0], src, xsrc, unit)
        runs += [W.dep_line(line), line]
        exps.append('EXPECT ' + OUT(key, unit))
    assert len(runs) == 10 and len(exps) == 5 and len(set(exps)) == 5
    return runs, exps


# ---- file parts ----
def commands():
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read())


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 953
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']}
    return w


def stage_check():
    bw = base_check()
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    added = {'src/' + src: h for unit, src, xsrc, h, funcs in ADDED}
    assert set(w) == set(bw) | set(added) and not (set(added) & set(bw)) and all(w[k] == bw[k] for k in bw) and all(w[k] == h for k, h in added.items())
    assert all(sha('07_kernel/src/' + src) == h for unit, src, xsrc, h, funcs in UNITS)
    assert w['src/machdep/i386/unix_startup.c'] == sha('07_kernel/src/machdep/i386/unix_startup.c') == UNITS[4][3]
    assert m == dict(plan=955, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, added=added, sources={'src/' + s: '07_kernel/src/' + s for u, s, x, h, f in ADDED})
    return w


def cmd_stage():
    base_check()
    assert not os.path.exists(STAGE), STAGE
    shutil.copytree(BASE, STAGE, symlinks=False)
    for unit, src, xsrc, h, funcs in ADDED:
        d = os.path.join(STAGE, 'src', src)
        assert not os.path.exists(d) and sha('07_kernel/src/' + src) == h
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile('07_kernel/src/' + src, d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=955, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, added={'src/' + src: h for unit, src, xsrc, h, funcs in ADDED},
                   sources={'src/' + s: '07_kernel/src/' + s for u, s, x, h, f in ADDED}), open(STAGE + '.manifest.json', 'w'), indent=1)
    w = stage_check()
    print('stage', STAGE, len(w), 'added', len(ADDED))


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 955 (D269): the five plan 954 eligible 07 files compiled unchanged for SPARC (plan 947 x lines of the paired x86 files), from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def outputs_map(exps):
    return {2 * k + 1: exps[k].split()[1] for k in range(len(exps))}


def cmd_collect_ok(path):
    runs, exps = commands()
    rdir = os.path.join('08_build/runs', RID)
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, outputs_map(exps))
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(runs, exps):
    """the plan 949 run checks (m4_sparc_mdb.run_info logic) for this run."""
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    outputs = outputs_map(exps)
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
        chk['failure_shape'] = bool(failed) and os.path.exists(COLLECT) and MDC.collect_ok(open(COLLECT).read(), failed, outputs)
    logs = {k: dict(err=sha(os.path.join(base, '_log', '%02d.err' % k)), out=sha(os.path.join(base, '_log', '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, base, status, chk, logs, failed


def cmd_compare(outp):
    import macho_obj
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check()
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP955]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = all(MDC.contiguous(f) and all(O.single(n) == a and O.extent(a) == s for n, a, s in f) for u, src, x, h, f in UNITS)
    r954 = json.load(open(REC954[0]))
    S['survey_ok'] = sha(REC954[0]).startswith(REC954[1]) and all(r954['files'][src]['c_whole_object_eligible'] is True for u, src, x, h, f in UNITS)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'survey_ok'))
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    runs, exps = commands()
    rdir, pub, base, status, chk, logs, failed = run_info(runs, exps)
    run_ok = all(chk.values())
    R = collections.OrderedDict(run=RID, published=pub, status=status, run_checks=chk, failed_commands={str(k): v for k, v in sorted(failed.items())}, logs=logs)
    U = collections.OrderedDict()
    for j, (unit, src, xsrc, h, funcs) in enumerate(UNITS):
        key = exps[j].split()[1].split('__')[1]
        u = collections.OrderedDict(source='07_kernel/src/' + src, source_sha256=h, line_from=xsrc, index=[2 * j, 2 * j + 1])
        p = os.path.join(base, OUT(key, unit))
        dep_ok = run_ok and status[2 * j][1] == '0'
        compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
        u['dep_stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read().decode('latin1')[:2000]
        u['stderr'] = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read().decode('latin1')[:2000]
        if compiled:
            ob = macho_obj.parse(open(p, 'rb').read())
            u['object'] = [p, sha(p)]
            u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
            syms = obj_symbols(ob)
            u['symbols'] = sorted(syms)
            g = MDB.gates(ob, syms, funcs, None, None, orig_names)
            u['gates'] = g
            has_text = any(s['sectname'] == '__text' and s['size'] for s in ob['sections'])
            if has_text:
                c = O.mod.compare(O.img, p, {'__TEXT,__text': funcs[0][1]}, None, {'__TEXT,__text'})
                u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
                u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
                u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                       bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
            else:
                u['l1'], u['placements'], u['functions'] = dict(verdict=None, reasons=['no __text']), {}, []
            u.update(MDB.judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], funcs, None, S['global_ok']))
        else:
            u.update(MDB.judge(run_ok, dep_ok, False, None, None, None, None, funcs, None, S['global_ok']))
        U[unit] = u
    R['units'] = U
    S['run'] = R
    S['statuses'] = {k: v['status'] for k, v in U.items()}
    S['supported'] = [k for k, v in U.items() if v['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', STAGE + '.manifest.json', FP_BASE, REC954[0], W.G1X_CMD] + list(FP955) + ['07_kernel/src/' + s for u, s, x, h, f in UNITS] + \
        [os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + ([COLLECT] if os.path.exists(COLLECT) else [])
    json.dump(dict(plan=955, decision='D269', stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_mde.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the 07 files compiled unchanged with the plan 947 lines of the '
                          'paired x86 files; the unit boundaries are the plan 944 M2 key rows; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run=dict(published=pub, failed=R['failed_commands'], checks_ok=run_ok), statuses=S['statuses'], supported=S['supported'],
                          diag={k: (v.get('sections'), v.get('l1', {}) and v['l1'].get('verdict'), [(f['verdict'], f['bytes']) for f in v.get('functions', []) if f['section'] == '__TEXT,__text'])
                                for k, v in U.items()}), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1])
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
