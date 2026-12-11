#!/usr/bin/env python3
"""m4_sparc_ccn.py -- plan 1003 (M4-SPARC-73, D341): the notice probe of the two K2 texts before they go to 07.  The n01 texts
(scratch/p1003/n01/machine_clock.c and fault_copy.c, made by scratch/p1003/make_n01.py) differ from the plan 1002 p07 texts only in comments
(machine_clock.c: a new head comment, the probe comment and MARK removed; fault_copy.c: the Darwin 0.1 ppc APSL and Apple/NeXT notices, the
Modified line and a new SPARC comment, the probe comment and MARK removed); code() of each equals the p07 text's.  They are added at
src/machdep/sparc/ to a copy of m3p1000-stage (m4p1003-n01-stage) and compiled by the plan 1002 p07 lines of the two K2 units (RUN 0-3 of
m4p1002-sparc-p07.cmd, output renamed only, P1002p07__<key>__<unit>.o -> N1003n01__<key>__<unit>.o; the joined clockcopy unit is not
compiled), one run m4p1003-sparc-n01.  Each unit is judged with the plan 1002 functions of m4_sparc_ccm (gates, want_places, const_check,
judge; original_ok once; relocation targets m4_sparc_fbm.reloc_targets), and must also have the code view (m4_sparc_ckd.obj_view(...)[0])
of its p07 probe object and the p07 -M and compile logs byte for byte; file and debug-entry equality are recorded only.  The probe is
supported when every global check and the run checks hold, machine_clock is 'text and const supported, bss unverified' and fault_copy
'supported', each with the p07 code view and logs.  m4_sparc_ccm is used, not changed; 07 unchanged; SPARC only, compile only.
  python3 10_tools/reconstruction/m4_sparc_ccn.py stage | cmd | collect-ok COLLECT_OUTPUT | compare RECORD.json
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
import m4_sparc_ccm as X
from m5_sparc_vmkern import obj_symbols

NN = 'n01'
UNITS = collections.OrderedDict([('machine_clock', 'C'), ('fault_copy', 'F')])
SRC = {u: 'scratch/p1003/n01/%s.c' % u for u in UNITS}
SRC_SHA = {'machine_clock': '06606bbe', 'fault_copy': '6f73b994'}
P07 = '07'
P07_SRC = {u: X.cand(P07, u) for u in UNITS}
P07_OBJ = {'machine_clock': 'ff90d319', 'fault_copy': 'd537954c'}
P07_J = {u: j for j, u in enumerate(X.UNITS) if u in UNITS}            # the unit's place in the p07 run (0, 1; clockcopy is 2)
REC1002 = ('09_validation/reconstruction/m4-sparc-ccm-1002-20261211.json', '8d911f46')
STAGE = '08_build/runs/tools/m4p1003-n01-stage'
RID = 'm4p1003-sparc-n01'
FP = ('08_build/artifacts/m4p1003/n01-tools-pre.txt', '08_build/artifacts/m4p1003/n01-tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1002/p07-tools-post.txt'
COLLECT = 'scratch/p1003/collect-n01.out'
STATUS_WANT = {'machine_clock': X.STATUS_BSS, 'fault_copy': 'supported'}
out = lambda u: 'N1003%s__%s__%s.o' % (NN, UNITS[u], u)
rel = X.rel


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ccn.py) ----
def code(t):
    """the text without comments and blank lines, white space folded (the make_n01.py comparison)."""
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n') if l.strip()]


def lines_from(runs07, exps07):
    """the n01 lines from the p07 lines: RUN 0-3 (machine_clock, fault_copy; -M then compile) and EXPECT 0-1, each compile output renamed
    P1002p07__<key>__<unit>.o -> N1003n01__<key>__<unit>.o; the -M lines unchanged; clockcopy left out."""
    assert list(X.UNITS) == ['machine_clock', 'fault_copy', 'clockcopy'] and [X.UNITS[u][0] for u in UNITS] == list(UNITS.values())
    assert len(runs07) == 6 and exps07 == ['EXPECT ' + X.out(P07, u) for u in X.UNITS]
    R, E = [], []
    for j, u in enumerate(UNITS):
        dep, comp = runs07[2 * j], runs07[2 * j + 1]
        b = comp.split()
        assert dep.split()[-2:] == ['-M', 'src/' + rel(u)] and b[b.index('-c') + 1] == 'src/' + rel(u) and b[-2:] == ['-o', 'stage/' + X.out(P07, u)]
        nb = list(b)
        nb[-1] = 'stage/' + out(u)
        assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
        R += [dep, ' '.join(nb)]
        E.append('EXPECT ' + out(u))
    assert sum(l.count('clockcopy') + l.count('P1002') for l in R + E) == 0
    return R, E


def unit_ok(un, u):
    """the ccm judgement wanted for the unit, the p07 code view and logs, empty stderr, statuses 0."""
    base = bool(u.get('code_equal_p07') is True and u.get('logs_equal_p07') is True and u.get('stderr_empty') is True
                and u.get('cmd_status') == ['0', '0'] and (u.get('const') or {}).get('ok') is True and u.get('text_const_supported') is True
                and u.get('status') == STATUS_WANT.get(un))
    if un == 'machine_clock':
        return bool(base and u.get('supported') is False and u.get('bss_only_unverified') is True)
    return bool(base and un == 'fault_copy' and u.get('supported') is True and u.get('bss_only_unverified') is False)


# ---- file parts ----
def commands():
    runs, exps = X.commands(P07)
    frozen = open(os.path.join('08_build/runs/tools', X.rid(P07) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return lines_from(runs, exps)


def sources_ok():
    s = {u: open(SRC[u], encoding='ascii').read() for u in UNITS}
    p = {u: open(P07_SRC[u], encoding='ascii').read() for u in UNITS}
    r = json.load(open(REC1002[0]))
    return all(sha(SRC[u]).startswith(SRC_SHA[u]) and code(s[u]) == code(p[u]) and s[u] != p[u]
               and sha(P07_SRC[u]) == r['summary']['units'][u]['source_sha256'] for u in UNITS)


def stage_check():
    bw = X.base_check()
    assert sources_ok()
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    added = {rel(u): sha(SRC[u]) for u in UNITS}
    assert set(w) == set(bw) | set(added) and len(w) == len(bw) + len(UNITS) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == h for k, h in added.items())
    assert m == dict(plan=1003, iteration=NN, base=X.BASE, base_manifest_sha256=X.BASE_SHA, stage=STAGE, added=added,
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
    json.dump(dict(plan=1003, iteration=NN, base=X.BASE, base_manifest_sha256=X.BASE_SHA, stage=STAGE, added={rel(u): sha(SRC[u]) for u in UNITS},
                   sources={rel(u): SRC[u] for u in UNITS}), open(STAGE + '.manifest.json', 'w'), indent=1)
    w = stage_check()
    print('stage', STAGE, len(w), 'added', len(UNITS))


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1003 (n01): the notice probe of the K2 units machine_clock and fault_copy compiled for SPARC (the plan 1002 p07 lines, '
                'output renamed only), from %s\n' % STAGE)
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
    """the plan 1002 run checks (m4_sparc_ccm.run_info) for this run; a failed run is not continued (published output required)."""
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
    """m4_sparc_ccm.compare_unit for the n01 object (paths of this run), with the p07 code view and logs."""
    import macho_obj
    import sparc_reloc as R
    logd = os.path.join(rdir, 'out', '_log')
    plog = os.path.join('08_build/runs', X.rid(P07), 'out', '_log')
    pj = P07_J[un]
    u = collections.OrderedDict(index=[2 * j, 2 * j + 1], p07_index=[2 * pj, 2 * pj + 1], source=SRC[un], source_sha256=sha(SRC[un]))
    p = os.path.join(rdir, 'out', out(un))
    dd = open(p, 'rb').read()
    u['object'] = [p, sha(p)]
    u['cmd_status'] = [status[2 * j][1], status[2 * j + 1][1]] if len(status) > 2 * j + 1 else None
    u['logs_equal_p07'] = VA.log(logd, 2 * j) == VA.log(plog, 2 * pj) and VA.log(logd, 2 * j + 1) == VA.log(plog, 2 * pj + 1)
    de, ce = VA.log(logd, 2 * j)[0], VA.log(logd, 2 * j + 1)[0]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    pp = os.path.join('08_build/runs', X.rid(P07), 'out', X.out(P07, un))
    pd = open(pp, 'rb').read()
    ob, pob = macho_obj.parse(dd), macho_obj.parse(pd)
    u['p07_object'] = [pp, sha(pp)]
    u['code_equal_p07'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = sum(1 for x, y in zip(sa, sb) if x != y) + abs(len(sa) - len(sb))
    u['file_equal_p07'] = dd == pd
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
    tg = FBM.reloc_targets(ob, dd)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = X.gates(ob, syms, un, original_names, image_names, tg)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in X.want_places(un).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    cs = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__const')]
    l1c = (c.get('sections') or {}).get('__TEXT,__const')
    u['const'] = X.const_check(un, dd[cs[0]['offset']:cs[0]['offset'] + cs[0]['size']] if len(cs) == 1 else None,
                               cs[0]['relocs'] if len(cs) == 1 else [], O.img.read(X.CONST[0], X.CONST[1]), l1c)
    tsec = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__TEXT', '__text')][0]
    bidx = [x['index'] for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__bss')]
    u['bss_relocs'] = 0
    if bidx:                                                              # the m4_sparc_ccm count
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                u['bss_relocs'] += 1
            elif r.get('scattered') and r.get('value') is not None and any(x['index'] == bidx[0] and x['addr'] <= r['value'] < x['addr'] + x['size'] for x in ob['sections']):
                u['bss_relocs'] += 1
    dep_ok = run_ok and u['cmd_status'] is not None and u['cmd_status'][0] == '0'
    compiled = run_ok and u['cmd_status'] is not None and u['cmd_status'][1] == '0'
    u.update(X.judge(un, run_ok, dep_ok, compiled, g, u['l1'], u['placements'], u['functions'], global_ok, u['const']['ok'], u['stderr_empty'],
                     u['bss_relocs']))
    u['ok'] = unit_ok(un, u)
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
    r = json.load(open(REC1002[0]))
    S['previous_ok'] = (sha(REC1002[0]).startswith(REC1002[1]) and r['iteration'] == 'p' + P07 and r['summary']['forms'] == {'K2': True, 'K1': True}
                        and all(r['summary']['units'][u]['status'] == STATUS_WANT[u] for u in UNITS)
                        and all(sha(os.path.join('08_build/runs', X.rid(P07), 'out', X.out(P07, u))).startswith(P07_OBJ[u])
                                and sha(os.path.join('08_build/runs', X.rid(P07), 'out', X.out(P07, u))) == r['summary']['units'][u]['object'][1] for u in UNITS)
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
    S['supported_n01'] = bool(S['global_ok'] and S['run_ok'] and all(v['ok'] for v in S['units'].values()))
    here = os.path.dirname(os.path.abspath(__file__))
    files = [X.BASE + '.manifest.json', STAGE + '.manifest.json', FP_BASE, REC1002[0]] + list(SRC.values()) + list(P07_SRC.values()) + list(FP) + \
        [os.path.join('08_build/runs/tools', X.rid(P07) + '.cmd'), os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'),
         os.path.join(rdir, 'output.manifest')] + [os.path.join('08_build/runs', X.rid(P07), 'out', X.out(P07, u)) for u in UNITS]
    json.dump(dict(plan=1003, decision=['D341'], iteration=NN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_ccn.py', 'm4_sparc_ccm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                  'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the n01 texts differ from the plan 1002 p07 '
                          'texts in comments only (fault_copy.c carries the Darwin 0.1 ppc notices because lbcopytoz, copyinstr and copyoutstr '
                          'follow the Darwin ppc text, plan 1002.5); a zero-fill __bss cannot be compared by content; names are provisional; a '
                          'supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks={k: S[k] for k in ('image_sha_ok', 'sources_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')},
                          run_ok=S['run_ok'], supported_n01=S['supported_n01'],
                          units={k: dict(status=v['status'], ok=v['ok'], code_equal_p07=v['code_equal_p07'], logs_equal_p07=v['logs_equal_p07'],
                                         file_equal_p07=v['file_equal_p07'], stabs=v['stabs'], stab_differences=v['stab_differences'], l1=v['l1'],
                                         const=v['const'], commons=v['commons'], cmd_status=v['cmd_status'], stderr=v['stderr'][:1500])
                                 for k, v in S['units'].items()}), indent=1))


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
