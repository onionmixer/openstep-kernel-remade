#!/usr/bin/env python3
"""m4_sparc_fsn.py -- plan 1005 (M4-SPARC-75, D343): the notice probe of the two FM_P texts before they go to 07.  The n01 texts
(scratch/p1005/n01/fillsysinfo.c and fpu.c, made by scratch/p1005/make_n01.py) differ from the plan 1004 p04 unit texts fsysmem.c and fpu.c
only in comments (a new head comment in place of the probe comment; the MARK line removed); code() of each equals the p04 text's.  They are
added at src/machdep/sparc/ to a copy of m3p1003-stage (m4p1005-n01-stage) and compiled by the plan 1004 p04 lines of the units fsysmem and
fpu (RUN 0-3 of m4p1004-sparc-p04.cmd): the output renamed P1004p04__<key>__<unit>.o -> N1005n01__<key>__<name>.o and, for fsysmem only, the
source path src/src/machdep/sparc/fsysmem.c -> fillsysinfo.c in the -M and compile lines (the joined fsysmemfpu unit is not compiled), one
run m4p1005-sparc-n01.  Each unit is judged with the plan 1004 functions of m4_sparc_fsm under its probe key (gates, want_places, data_check,
judge; original_ok once; relocation targets m4_sparc_fbm.reloc_targets) and must also have the code view (m4_sparc_ckd.obj_view(...)[0]) of
its p04 probe object and the p04 -M and compile logs byte for byte, the fillsysinfo -M stdout after the one anchored prefix rename
'fsysmem.o: src/src/machdep/sparc/fsysmem.c' -> 'fillsysinfo.o: src/src/machdep/sparc/fillsysinfo.c'; file and debug-entry equality are
recorded only.  The probe is supported when every global check and the run checks hold and both units are 'supported' with the p04 code
view and logs; compare exits 1 after writing the record when it is not (plan 1005.4).  m4_sparc_fsm is used, not changed; 07 unchanged;
SPARC only, compile only.
  python3 10_tools/reconstruction/m4_sparc_fsn.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m5_sparc_vuadopt as VA
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_fsm as X
from m5_sparc_vmkern import obj_symbols

NN = 'n01'
UNITS = collections.OrderedDict([('fillsysinfo', ('fsysmem', 'FM')), ('fpu', ('fpu', 'P'))])    # name: (probe key, output key)
SRC = {u: 'scratch/p1005/n01/%s.c' % u for u in UNITS}
SRC_SHA = {'fillsysinfo': 'f40810ff', 'fpu': 'c64b6654'}
P04 = '04'
P04_SRC = {u: X.cand(P04, pu) for u, (pu, k) in UNITS.items()}
P04_OBJ = {'fillsysinfo': '602ca442', 'fpu': '41372761'}
P04_J = {u: list(X.UNITS).index(pu) for u, (pu, k) in UNITS.items()}       # the probe unit's place in the p04 run (0, 1; fsysmemfpu is 2)
REC1004 = ('09_validation/reconstruction/m4-sparc-fsm-1004-20261211.json', 'c8df01e4')
STAGE = '08_build/runs/tools/m4p1005-n01-stage'
RID = 'm4p1005-sparc-n01'
FP = ('08_build/artifacts/m4p1005/n01-tools-pre.txt', '08_build/artifacts/m4p1005/n01-tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1004/p04-tools-post.txt'
COLLECT = 'scratch/p1005/collect-n01.out'
LOG_OLD = b'fsysmem.o: src/src/machdep/sparc/fsysmem.c'
LOG_NEW = b'fillsysinfo.o: src/src/machdep/sparc/fillsysinfo.c'
out = lambda u: 'N1005%s__%s__%s.o' % (NN, UNITS[u][1], u)
rel = X.rel


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_fsn.py) ----
def code(t):
    """the text without comments and blank lines, white space folded (the make_n01.py comparison)."""
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n') if l.strip()]


def lines_from(runs04, exps04):
    """the n01 lines from the p04 lines: RUN 0-3 (fsysmem, fpu; -M then compile) and EXPECT 0-1; each compile output renamed
    P1004p04__<key>__<unit>.o -> N1005n01__<key>__<name>.o; for fsysmem the source path token renamed in both lines (fillsysinfo.c);
    no other token changes; fsysmemfpu left out."""
    assert list(X.UNITS) == ['fsysmem', 'fpu', 'fsysmemfpu'] and [X.UNITS[pu][0] for pu, k in UNITS.values()] == [k for pu, k in UNITS.values()]
    assert len(runs04) == 6 and exps04 == ['EXPECT ' + X.out(P04, u) for u in X.UNITS]
    R, E = [], []
    for u, (pu, k) in UNITS.items():
        j = P04_J[u]
        dep, comp = runs04[2 * j].split(), runs04[2 * j + 1].split()
        ic = comp.index('-c')
        assert dep[-2:] == ['-M', 'src/' + rel(pu)] and comp[ic + 1] == 'src/' + rel(pu) and comp[-2:] == ['-o', 'stage/' + X.out(P04, pu)]
        nd, nc = list(dep), list(comp)
        nd[-1] = 'src/' + rel(u)
        nc[ic + 1] = 'src/' + rel(u)
        nc[-1] = 'stage/' + out(u)
        assert [i for i in range(len(dep)) if dep[i] != nd[i]] == ([len(dep) - 1] if u != pu else [])
        assert [i for i in range(len(comp)) if comp[i] != nc[i]] == ([ic + 1, len(comp) - 1] if u != pu else [len(comp) - 1])
        R += [' '.join(nd), ' '.join(nc)]
        E.append('EXPECT ' + out(u))
    assert sum(l.count('fsysmem') + l.count('P1004') for l in R + E) == 0
    return R, E


def log_expected(u, p04_out):
    """the -M stdout wanted for the n01 unit from the p04 one: fpu unchanged; fillsysinfo with the one anchored prefix rename (the p04 stdout
    holds 'fsysmem' exactly twice, both in that prefix)."""
    if u == 'fpu':
        return p04_out
    assert u == 'fillsysinfo' and p04_out.startswith(LOG_OLD) and p04_out.count(b'fsysmem') == 2 and LOG_OLD.count(b'fsysmem') == 2
    return LOG_NEW + p04_out[len(LOG_OLD):]


def unit_ok(u):
    """the fsm judgement 'supported', the p04 code view and logs, empty stderr, statuses 0, data check true, no COMMON."""
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('code_equal_p04') is True and u.get('logs_equal_p04') is True
                and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True
                and u.get('commons') == [])


def verdict(S):
    return bool(S.get('global_ok') is True and S.get('run_ok') is True and len(S.get('units') or {}) == len(UNITS)
                and all(unit_ok(v) for v in S['units'].values()))


# ---- file parts ----
def commands():
    runs, exps = X.commands(P04)
    frozen = open(os.path.join('08_build/runs/tools', X.rid(P04) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return lines_from(runs, exps)


def sources_ok():
    s = {u: open(SRC[u], encoding='ascii').read() for u in UNITS}
    p = {u: open(P04_SRC[u], encoding='ascii').read() for u in UNITS}
    r = json.load(open(REC1004[0]))
    return all(sha(SRC[u]).startswith(SRC_SHA[u]) and code(s[u]) == code(p[u]) and s[u] != p[u]
               and sha(P04_SRC[u]) == r['summary']['units'][UNITS[u][0]]['source_sha256'] for u in UNITS)


def stage_check():
    bw = X.base_check()
    assert sources_ok()
    assert all(rel(u) not in bw for u in UNITS)
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    added = {rel(u): sha(SRC[u]) for u in UNITS}
    assert set(w) == set(bw) | set(added) and len(w) == len(bw) + len(UNITS) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == h for k, h in added.items())
    assert m == dict(plan=1005, iteration=NN, base=X.BASE, base_manifest_sha256=X.BASE_SHA, stage=STAGE, added=added,
                     sources={rel(u): SRC[u] for u in UNITS})
    return w


def cmd_stage():
    X.base_check()
    assert sources_ok()
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json'), STAGE
    shutil.copytree(X.BASE, STAGE, symlinks=False)
    for u in UNITS:
        d = os.path.join(STAGE, rel(u))
        assert not os.path.exists(d)
        shutil.copyfile(SRC[u], d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=1005, iteration=NN, base=X.BASE, base_manifest_sha256=X.BASE_SHA, stage=STAGE, added={rel(u): sha(SRC[u]) for u in UNITS},
                   sources={rel(u): SRC[u] for u in UNITS}), open(STAGE + '.manifest.json', 'w'), indent=1)
    w = stage_check()
    print('stage', STAGE, len(w), 'added', len(UNITS))


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1005 (n01): the notice probe of the FM_P units fillsysinfo and fpu compiled for SPARC (the plan 1004 p04 lines of fsysmem and '
                'fpu, output renamed and the fsysmem source path renamed fillsysinfo.c), from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def outputs_map(exps):
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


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
    """the plan 1003 notice-probe run checks for this run; a failed run is not continued (published output required)."""
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, r_)) == h and os.path.getsize(os.path.join(rdir, r_)) == int(sz)
                                 for h, sz, r_ in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    chk['published'] = os.path.isdir(os.path.join(rdir, 'out'))
    status = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()] if chk['published'] else []
    chk['status'] = VA.status_ok(status, len(runs))
    chk['output_manifest'] = chk['published'] and VA.output_manifest_ok(rdir, [e.split()[1] for e in exps])
    return rdir, status, chk


def compare_unit(un, j, O, rdir, status, run_ok, global_ok, original_names, image_names):
    """m4_sparc_fsm.compare_unit for the n01 object (paths of this run, the probe key), with the p04 code view and logs."""
    import macho_obj
    pu = UNITS[un][0]
    logd = os.path.join(rdir, 'out', '_log')
    plog = os.path.join('08_build/runs', X.rid(P04), 'out', '_log')
    pj = P04_J[un]
    u = collections.OrderedDict(index=[2 * j, 2 * j + 1], p04_index=[2 * pj, 2 * pj + 1], probe_key=pu, source=SRC[un], source_sha256=sha(SRC[un]))
    p = os.path.join(rdir, 'out', out(un))
    dd = open(p, 'rb').read()
    u['object'] = [p, sha(p)]
    u['cmd_status'] = [status[2 * j][1], status[2 * j + 1][1]] if len(status) > 2 * j + 1 else None
    de, do = VA.log(logd, 2 * j)
    ce, co = VA.log(logd, 2 * j + 1)
    pde, pdo = VA.log(plog, 2 * pj)
    u['logs_equal_p04'] = (do == log_expected(un, pdo) and de == pde and (ce, co) == VA.log(plog, 2 * pj + 1))
    u['dep_stdout_bytes'] = [len(do), len(pdo)]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    pp = os.path.join('08_build/runs', X.rid(P04), 'out', X.out(P04, pu))
    pd = open(pp, 'rb').read()
    ob, pob = macho_obj.parse(dd), macho_obj.parse(pd)
    u['p04_object'] = [pp, sha(pp)]
    u['code_equal_p04'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = sum(1 for x, y in zip(sa, sb) if x != y) + abs(len(sa) - len(sb))
    u['file_equal_p04'] = dd == pd
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
    tg = FBM.reloc_targets(ob, dd)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = X.gates(ob, syms, pu, original_names, image_names, tg)
    u['gates'] = g
    s = X.spec(pu)
    places = {k: int(v, 16) for k, v in X.want_places(pu).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    orig = O.img.read(s['data']['addr'], s['data']['orig'])
    u['data'] = X.data_check(pu, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                             ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    dep_ok = run_ok and u['cmd_status'] is not None and u['cmd_status'][0] == '0'
    compiled = run_ok and u['cmd_status'] is not None and u['cmd_status'][1] == '0'
    u.update(X.judge(pu, run_ok, dep_ok, compiled, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty']))
    u['ok'] = unit_ok(u)
    return u


def cmd_compare(outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['sources_ok'] = sources_ok()
    try:
        stage_check()
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = X.original_ok(O)
    r = json.load(open(REC1004[0]))
    S['previous_ok'] = (sha(REC1004[0]).startswith(REC1004[1]) and r['iteration'] == 'p' + P04 and r['summary']['forms'] == {'FM_P': True, 'S1': True}
                        and all(r['summary']['units'][pu]['status'] == 'supported' for pu, k in UNITS.values())
                        and all(sha(os.path.join('08_build/runs', X.rid(P04), 'out', X.out(P04, pu))).startswith(P04_OBJ[u])
                                and sha(os.path.join('08_build/runs', X.rid(P04), 'out', X.out(P04, pu))) == r['summary']['units'][pu]['object'][1]
                                for u, (pu, k) in UNITS.items())
                        and sha(FP_BASE) == r['inputs'][FP_BASE])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'sources_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands()
    rdir, status, chk = run_info(runs, exps)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    S['units'] = collections.OrderedDict((u, compare_unit(u, j, O, rdir, status, S['run_ok'], S['global_ok'], original_names, image_names))
                                         for j, u in enumerate(UNITS))
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['supported_n01'] = verdict(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [X.BASE + '.manifest.json', STAGE + '.manifest.json', FP_BASE, REC1004[0]] + list(SRC.values()) + list(P04_SRC.values()) + list(FP) + \
        [os.path.join('08_build/runs/tools', X.rid(P04) + '.cmd'), os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'),
         os.path.join(rdir, 'output.manifest')] + [os.path.join('08_build/runs', X.rid(P04), 'out', X.out(P04, pu)) for pu, k in UNITS.values()]
    json.dump(dict(plan=1005, decision=['D343'], iteration=NN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_fsn.py', 'm4_sparc_fsm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                  'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the n01 texts differ from the plan 1004 p04 '
                          'unit texts in comments only (no reference text; authored from the bytes); fsysmem.c is renamed fillsysinfo.c after its '
                          'sccsid string, fpu.c keeps its provisional name; the division into two files is the user choice (D343), the bytes do not '
                          'decide it; names are provisional; a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks={k: S[k] for k in ('image_sha_ok', 'sources_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')},
                          run_ok=S['run_ok'], supported_n01=S['supported_n01'],
                          units={k: dict(status=v['status'], ok=v['ok'], code_equal_p04=v['code_equal_p04'], logs_equal_p04=v['logs_equal_p04'],
                                         dep_stdout_bytes=v['dep_stdout_bytes'], file_equal_p04=v['file_equal_p04'], stabs=v['stabs'],
                                         stab_differences=v['stab_differences'], l1=v['l1'], data=v['data'], commons=v['commons'],
                                         cmd_status=v['cmd_status'], stderr=v['stderr'][:1500])
                                 for k, v in S['units'].items()}), indent=1))
    return S['supported_n01']


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1])
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
